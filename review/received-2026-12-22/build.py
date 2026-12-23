"""Independent fresh-module replay. Submitted Python and Lake configurations are not run."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import time
import zipfile

ALLOWED_AXIOMS = {'propext', 'Classical.choice', 'Quot.sound'}
PACKLEAN_OPTIONS = ['-Dpp.unicode.fun=true', '-DrelaxedAutoImplicit=false',
                    '-Dweak.linter.mathlibStandardSet=true', '-DmaxSynthPendingDepth=3']


def proc_numbers(path):
    try:
        values = {}
        for line in path.read_text().splitlines():
            if ':' not in line:
                continue
            key, value = line.split(':', 1)
            tokens = value.split()
            if tokens and tokens[0].isdigit():
                values[key] = int(tokens[0]) * 1024
        return values
    except (FileNotFoundError, ProcessLookupError):
        return {}


def guarded_lean(command, cwd, env, log):
    """Serial Lean subprocess; no Lean heap cap, but stop before host exhaustion."""
    start = time.monotonic()
    peak_rss, peak_swap, stop = 0, 0, None
    with log.open('wb') as stream:
        process = subprocess.Popen(command, cwd=cwd, env=env, stdout=stream,
                                   stderr=subprocess.STDOUT, start_new_session=True)
        while process.poll() is None:
            usage = proc_numbers(Path('/proc') / str(process.pid) / 'status')
            peak_rss = max(peak_rss, usage.get('VmRSS', 0), usage.get('VmHWM', 0))
            peak_swap = max(peak_swap, usage.get('VmSwap', 0))
            memory = proc_numbers(Path('/proc/meminfo'))
            if memory and memory.get('MemAvailable', 0) + memory.get('SwapFree', 0) < 1024**3:
                stop = 'host RAM plus free swap below 1 GiB'
            if time.monotonic() - start > 900:
                stop = '900-second subprocess deadline'
            if stop:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                stream.write(('\nREVIEW RESOURCE GUARD: ' + stop + '\n').encode())
                break
            time.sleep(0.5)
        code = process.wait()
    return {'exit_code': code, 'seconds': round(time.monotonic()-start, 3),
            'peak_rss_bytes': peak_rss, 'peak_swap_bytes': peak_swap,
            'resource_guard': stop}


def run_project(project, source, output, dependencies, lean, resume=None):
    name = project['id']
    root = source / name
    lib = output / name / 'lib'
    logs = output / name / 'logs'
    lib.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    if any(lib.rglob('*.olean')):
        raise ValueError('Project output must be fresh: ' + str(lib))
    env = {key: value for key, value in os.environ.items() if not key.startswith('LEAN_')}
    env.update(LEAN_PATH=os.pathsep.join([str(lib), *dependencies]), LEAN_NUM_THREADS='1')
    modules = {m['name']: m for m in project['modules']}
    done, failed, pending = set(), {}, set(modules)
    records = []
    if resume:
        previous = json.loads((resume / name / 'build.json').read_text(encoding='utf8'))
        reusable = {row['module']: row for row in previous if row['exit_code'] == 0}
        for module, row in reusable.items():
            if module not in modules or row['source_sha256'] != modules[module]['sha256']:
                raise ValueError('Changed resumed source: ' + module)
            if not set(modules[module]['dependencies']) <= set(reusable):
                raise ValueError('Incomplete resumed dependency provenance: ' + module)
            old = resume / name / 'lib' / Path(*module.split('.')).with_suffix('.olean')
            if not old.is_file():
                raise ValueError('Missing resumed output: ' + module)
            digest = hashlib.sha256(old.read_bytes()).hexdigest()
            if row.get('output_sha256', digest) != digest:
                raise ValueError('Changed resumed output: ' + module)
            target = lib / old.relative_to(resume / name / 'lib')
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(old, target)
            old_log = resume / name / 'logs' / (module + '.txt')
            if old_log.is_file():
                shutil.copyfile(old_log, logs / old_log.name)
            records.append(dict(row, output_sha256=digest, resumed_from_run=51239297335,
                                compiler_options=row.get('compiler_options', ['-j', '1', '-M', '6000'])))
            done.add(module)
            pending.remove(module)
        print(name, 'RESUME', len(done), 'pinned successful modules', flush=True)
    (output / name / 'build.json').write_text(json.dumps(records, indent=2), encoding='utf8')

    def compile_one(module):
        m = modules[module]
        path = root / m['file']
        if hashlib.sha256(path.read_bytes()).hexdigest() != m['sha256']:
            raise ValueError('Changed source: ' + module)
        target = lib.joinpath(*module.split('.')).with_suffix('.olean')
        target.parent.mkdir(parents=True, exist_ok=True)
        options = ['-j', '1'] + (PACKLEAN_OPTIONS if module.startswith('PackLean.') else [])
        print(name, 'START', module, flush=True)
        measured = guarded_lean([lean, *options, '--root=' + str(root), '-o', str(target), str(path)],
                                root, env, logs / (module + '.txt'))
        row = dict(measured, module=module, source_sha256=m['sha256'], compiler_options=options)
        if measured['exit_code'] == 0:
            if not target.is_file():
                raise ValueError('Missing compiled output: ' + module)
            row['output_sha256'] = hashlib.sha256(target.read_bytes()).hexdigest()
        return row

    while pending:
        blocked = {m for m in pending if any(d in failed for d in modules[m]['dependencies'])}
        for m in blocked:
            failed[m] = 'dependency failed'
            pending.remove(m)
        ready = sorted(m for m in pending if set(modules[m]['dependencies']) <= done)
        if not ready:
            if not pending:
                break
            # Continue marking the transitive closure of blocked modules before declaring a cycle.
            if blocked:
                continue
            raise ValueError('Dependency cycle: ' + repr(sorted(pending)))
        for m in ready[:1]:
            pending.remove(m)
            row = compile_one(m)
            records.append(row)
            if row['exit_code'] == 0:
                done.add(m)
            else:
                failed[m] = row['exit_code']
            print(name, len(done), '/', len(modules), m, row['exit_code'], row['seconds'],
                  'RSS', row.get('peak_rss_bytes', 0), 'swap', row.get('peak_swap_bytes', 0), flush=True)
            (output / name / 'build.json').write_text(json.dumps(records, indent=2), encoding='utf8')
    result = {'project': name, 'source_snapshot': project['source_snapshot'],
              'total': len(modules), 'compiled': len(done), 'failed': failed, 'audited': [],
              'reused': sum('resumed_from_run' in row for row in records)}
    if not failed:
        wrapper = '\n'.join('import ' + m for m in sorted(modules)) + '\n\n'
        for declaration in project['declarations']:
            wrapper += '#check ' + declaration + '\n#print axioms ' + declaration + '\n'
        audit = root / 'ReceivedReviewAudit.lean'
        audit.write_text(wrapper, encoding='utf8')
        checked = guarded_lean([lean, '-j', '1', '--root=' + str(root), str(audit)],
                               root, env, output / name / 'audit.txt')
        text = (output / name / 'audit.txt').read_text(encoding='utf8', errors='replace')
        (output / name / 'audit.lean').write_text(wrapper, encoding='utf8')
        (output / name / 'audit.txt').write_text(text, encoding='utf8')
        rows = re.findall(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", text)
        actual = {n: {a.strip() for a in axioms.split(',') if a.strip()} for n, axioms in rows}
        for declaration in re.findall(r"'([^']+)' does not depend on any axioms", text):
            actual[declaration] = set()
        result['audit_resources'] = checked
        if checked['exit_code'] or set(actual) != set(project['declarations']):
            result['audit_error'] = 'Wrong or incomplete declaration audit'
        elif any(not axioms <= ALLOWED_AXIOMS for axioms in actual.values()):
            result['audit_error'] = 'Unexpected axioms'
        else:
            result['audited'] = sorted(actual)
            result['axioms'] = {n: sorted(v) for n, v in actual.items()}
    (output / name / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    print(json.dumps(result), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('bundle', type=Path)
    parser.add_argument('mathlib', type=Path)
    parser.add_argument('work', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--resume', type=Path)
    args = parser.parse_args()
    work, output, mathlib = args.work.resolve(), args.output.resolve(), args.mathlib.resolve()
    work.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.bundle) as archive:
        for item in archive.infolist():
            target = (work / item.filename).resolve()
            if not target.is_relative_to(work) or item.file_size > 8*1024*1024:
                raise ValueError('Unsafe source archive')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(item))
    plan = json.loads((work / 'plan.json').read_text(encoding='utf8'))
    for project in plan['projects']:
        for module in project['modules']:
            if hashlib.sha256((work / project['id'] / module['file']).read_bytes()).hexdigest() != module['sha256']:
                raise ValueError('Changed bundled source: ' + module['name'])
    lean = str(Path.home() / '.elan/bin/lean')
    version = subprocess.check_output([lean, '--version'], text=True)
    if '4.36.0-rc2' not in version or 'b35cb10cf2ced51a2fd1880cfdbf75c71ab7a35a' not in version:
        raise ValueError('Wrong compiler: ' + version)
    print(version, flush=True)
    head = subprocess.check_output(['git','-C',str(mathlib),'rev-parse','HEAD'],text=True).strip()
    if head != plan['mathlib_commit']:
        raise ValueError('Wrong Mathlib snapshot')
    manifest = json.loads((mathlib/'lake-manifest.json').read_text(encoding='utf8'))
    dependencies = [str(mathlib/'.lake/build/lib/lean')]
    for package in manifest['packages']:
        path = mathlib / '.lake/packages' / package['name']
        found = subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()
        if found != package['rev']:
            raise ValueError('Changed dependency: ' + package['name'])
        dependencies.append(str(path/'.lake/build/lib/lean'))
    if args.resume:
        prior = json.loads((args.resume / 'summary.json').read_text(encoding='utf8'))
        if (prior['compiler'] != version.strip() or prior['mathlib'] != head or
                prior['bundle_sha256'] != hashlib.sha256(args.bundle.read_bytes()).hexdigest()):
            raise ValueError('Resume compiler, Mathlib, or immutable source bundle differs')
        prior_projects = {project['project']: project for project in prior['projects']}
        if set(prior_projects) != {project['id'] for project in plan['projects']}:
            raise ValueError('Wrong resumed project set')
        for project in plan['projects']:
            old = prior_projects[project['id']]
            if old['source_snapshot'] != project['source_snapshot'] or old['total'] != len(project['modules']):
                raise ValueError('Wrong resumed project pin: ' + project['id'])
    results = [run_project(p, work, output, dependencies, lean, args.resume) for p in plan['projects']]
    (output/'summary.json').write_text(json.dumps({'compiler': version.strip(), 'mathlib': head,
                                                 'bundle_sha256': hashlib.sha256(args.bundle.read_bytes()).hexdigest(),
                                                 'projects': results}, indent=2), encoding='utf8')
    if any(r['failed'] or r.get('audit_error') for r in results):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
