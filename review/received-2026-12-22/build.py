"""Independent fresh-module replay. Submitted Python and Lake configurations are not run."""
import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
import zipfile

ALLOWED_AXIOMS = {'propext', 'Classical.choice', 'Quot.sound'}


def run_project(project, source, output, dependencies, lean):
    name = project['id']
    root = source / name
    lib = output / name / 'lib'
    logs = output / name / 'logs'
    lib.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, LEAN_PATH=os.pathsep.join([str(lib), *dependencies]))
    modules = {m['name']: m for m in project['modules']}
    done, failed, pending = set(), {}, set(modules)
    records = []

    def compile_one(module):
        m = modules[module]
        path = root / m['file']
        if hashlib.sha256(path.read_bytes()).hexdigest() != m['sha256']:
            raise ValueError('Changed source: ' + module)
        target = lib.joinpath(*module.split('.')).with_suffix('.olean')
        target.parent.mkdir(parents=True, exist_ok=True)
        start = time.monotonic()
        try:
            result = subprocess.run([lean, '-j', '1', '-M', '6000', '--root=' + str(root),
                                     '-o', str(target), str(path)], cwd=root, env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
            text, code = result.stdout.decode('utf8', errors='replace'), result.returncode
        except subprocess.TimeoutExpired as exc:
            text, code = str(exc), 124
        (logs / (module + '.txt')).write_text(text, encoding='utf8')
        return {'module': module, 'exit_code': code, 'seconds': round(time.monotonic()-start, 3),
                'source_sha256': m['sha256']}

    with ThreadPoolExecutor(max_workers=2) as pool:
        active = {}
        while pending or active:
            blocked = {m for m in pending if any(d in failed for d in modules[m]['dependencies'])}
            for m in blocked:
                failed[m] = 'dependency failed'
                pending.remove(m)
            ready = sorted(m for m in pending if set(modules[m]['dependencies']) <= done)
            for m in ready[:2-len(active)]:
                pending.remove(m)
                active[pool.submit(compile_one, m)] = m
            if not active:
                if pending:
                    raise ValueError('Dependency cycle: ' + repr(sorted(pending)))
                break
            completed, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in completed:
                m = active.pop(future)
                row = future.result()
                records.append(row)
                if row['exit_code'] == 0:
                    done.add(m)
                else:
                    failed[m] = row['exit_code']
                print(name, len(done), '/', len(modules), m, row['exit_code'], row['seconds'], flush=True)
                (output / name / 'build.json').write_text(json.dumps(records, indent=2), encoding='utf8')
    result = {'project': name, 'source_snapshot': project['source_snapshot'],
              'total': len(modules), 'compiled': len(done), 'failed': failed, 'audited': []}
    if not failed:
        wrapper = '\n'.join('import ' + m for m in sorted(modules)) + '\n\n'
        for declaration in project['declarations']:
            wrapper += '#check ' + declaration + '\n#print axioms ' + declaration + '\n'
        audit = root / 'ReceivedReviewAudit.lean'
        audit.write_text(wrapper, encoding='utf8')
        checked = subprocess.run([lean, '-j', '1', '-M', '6000', '--root=' + str(root), str(audit)],
                                 cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
        text = checked.stdout.decode('utf8', errors='replace')
        (output / name / 'audit.lean').write_text(wrapper, encoding='utf8')
        (output / name / 'audit.txt').write_text(text, encoding='utf8')
        rows = re.findall(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", text)
        actual = {n: {a.strip() for a in axioms.split(',') if a.strip()} for n, axioms in rows}
        for declaration in re.findall(r"'([^']+)' does not depend on any axioms", text):
            actual[declaration] = set()
        if checked.returncode or set(actual) != set(project['declarations']):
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
    results = [run_project(p, work, output, dependencies, lean) for p in plan['projects']]
    (output/'summary.json').write_text(json.dumps({'compiler': version.strip(), 'mathlib': head,
                                                 'bundle_sha256': hashlib.sha256(args.bundle.read_bytes()).hexdigest(),
                                                 'projects': results}, indent=2), encoding='utf8')
    if any(r['failed'] or r.get('audit_error') for r in results):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
