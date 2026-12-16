"""Independent Lean build of the proofs submitted in #232 (packing-optimality-certificates v1.4.0, commit 866435cc).

The import closure of PackLean.NS5L.All has 765 modules of the project (about 14 module-hours on the author's machine;
one module peaks at 18.9 GB). The build is split into shards that run on separate runners: one shard for each of the
21 main theorems (the import closure of its *Main module), and one for the other modules that NS5L/All.lean imports.
The assembly then compiles NS5L.All and the review's own check file (below) with the compiled modules of the shards.

  python3 lean232.py plan  LEAN_DIR OUT.json
  python3 lean232.py build LEAN_DIR PLAN.json SHARD|assemble [--procs P] [--deadline SECONDS]

Compiling uses review/150/lean150.py: each module is compiled directly with the pinned `lean` binary, in dependency
order, skipping modules whose .olean is already present. The memory reserved for a module while others run is taken
from the authors' build log (lean/build_log_ns5l.txt); it only schedules the build. Nothing in the submission is
trusted: the sources are those of the reviewed commit (the workflow checks their SHA-256 sums first) and the kernel
checks every proof while compiling.

The check file restates each of the 21 claims as written in the statement files (Spec*.lean) and proves it by the
case's main theorem, so the build fails unless each main theorem proves exactly that claim; it then prints the axioms
of each. It also restates the two closed forms of the antiprism values (`ap4incub_n02_closed`, `ap5incub_n02_closed`)."""
import json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '150'))
import lean150  # noqa: E402

ROOT = 'PackLean.NS5L.All'
CHECK = 'PackLean.Review232.Check'
# case -> (claim, as written in the statement files; main theorem)
CLAIMS = {
    'pr5incub_n02': ('IsMinEdge (prism 5 1) cube 2 2', 'pr5incub_n02_holds'),
    'pr8l15incub_n02': ('IsMinEdge (prism 8 (3 / 2)) cube 2 3', 'pr8l15incub_n02_holds'),
    'pr8l2incub_n02': ('IsMinEdge (prism 8 2) cube 2 4', 'pr8l2incub_n02_holds'),
    'pr12l3incub_n02': ('IsMinEdge (prism 12 3) cube 2 6', 'pr12l3incub_n02_holds'),
    'pr6l15incub_n02': ('IsMinEdge (prism 6 (3 / 2)) cube 2 3', 'pr6l15incub_n02_holds'),
    'ap4incub_n02': ('IsMinEdge (antiprism 4) cube 2 (2 * antiH 4)', 'ap4incub_n02_holds'),
    'ap5incub_n02': ('IsMinEdge (antiprism 5) cube 2 (2 * antiH 5)', 'ap5incub_n02_holds'),
    'pr3l3incub_n02': ('∃ s : ℝ, 267509 / 100000 ≤ s ∧ s ≤ 267510 / 100000 ∧ p3l3Poly s = 0 ∧\n    '
                       'IsMinEdge (prism 3 3) cube 2 s', 'pr3l3incub_n02_holds'),
    'pr3incub_n02': ('IsMinEdge (prism 3 1) cube 2 (√6 / 2)', 'pr3incub_n02_holds'),
    'pr8l3incub_n02': ('IsMinEdge (prism 8 3) cube 2 ((4 + 3 * √2) / 2)', 'pr8l3incub_n02_holds'),
    'pr6l3incub_n02': ('IsMinEdge (prism 6 3) cube 2 ((√2 + 2 * √6) / 2)', 'pr6l3incub_n02_holds'),
    'ap12incub_n02': ('IsMinEdge (antiprism 12) cube 2 (2 * circR 12 * cos (π / 24))', 'ap12incub_n02_holds'),
    'ap6incub_n02': ('IsMinEdge (antiprism 6) cube 2 ((√2 + √6) / 2)', 'ap6incub_n02_holds'),
    'ap8incub_n02': ('IsMinEdge (antiprism 8) cube 2 (2 * circR 8 * cos (π / 16))', 'ap8incub_n02_holds'),
    'pr6l2incub_n02': ('IsMinEdge (prism 6 2) cube 2 ((√2 + 2 * √6) / 2)', 'pr6l2incub_n02_holds'),
    'pr5l2incub_n02': ('IsMinEdge (prism 5 2) cube 2 ((√(650 + 290 * √5) - 15 - 5 * √5) / 4)', 'pr5l2incub_n02_holds'),
    'pr5l15incub_n02': ('IsMinEdge (prism 5 (3 / 2)) cube 2 ((√(650 + 290 * √5) - 15 - 5 * √5) / 4)', 'pr5l15incub_n02_holds'),
    'pr5l3incub_n02': ('IsMinEdge (prism 5 3) cube 2 3', 'pr5l3incub_n02_holds'),
    'pr5l3incub_n03': ('IsMinEdge (prism 5 3) cube 3 3', 'pr5l3incub_n03_holds'),
    'ap12incub_n03': ('IsMinEdge (antiprism 12) cube 3 (2 * circR 12 * cos (π / 24))', 'ap12incub_n03_holds'),
    'ap12incub_n04': ('IsMinEdge (antiprism 12) cube 4 (2 * circR 12 * cos (π / 24))', 'ap12incub_n04_holds'),
}
CLOSED = {'ap4incub_n02_closed': 'IsMinEdge (antiprism 4) cube 2 ((2 : ℝ) ^ (3 / 4 : ℝ))',
          'ap5incub_n02_closed': 'IsMinEdge (antiprism 5) cube 2 (√(2 + 2 * √5 / 5))'}


def check_source():
    out = [f'import {ROOT}\n', '/-! Review of #232: each main theorem proves exactly its claim, as written in the statement files. -/\n',
           'namespace PackLean.Review232\n', 'open Real PackLean.Formal PackLean.NS5L\n', 'noncomputable section\n']
    for case, (claim, thm) in CLAIMS.items():
        out.append(f'theorem review232_{case} :\n    {claim} :=\n  {thm}\n')
    for name, claim in CLOSED.items():
        out.append(f'theorem review232_{name} :\n    {claim} :=\n  {name}\n')
    out.append('end\n')
    for case in CLAIMS: out.append(f'#print axioms review232_{case}')
    for name in CLOSED: out.append(f'#print axioms review232_{name}')
    out.append('\nend PackLean.Review232\n')
    return '\n'.join(out)


def mem_from_log(lean_dir):
    """peak memory per module in the authors' build log, in MB (scheduling only)"""
    peaks = {}
    fn = os.path.join(lean_dir, 'build_log_ns5l.txt')
    if os.path.exists(fn):
        for line in open(fn, encoding='utf-8'):
            m = re.match(r'(PackLean\.[\w.]+): ok [\d.]+ s peak ([\d.]+) GB', line.strip())
            if m: peaks[m.group(1)] = int(float(m.group(2)) * 1024 * 1.1) + 300
    return peaks


def plan(lean_dir, out):
    mods = lean150.scan(lean_dir)
    need = lean150.closure(mods, [ROOT])
    missing = sorted(i for m in need for i in mods[m]['imps'] if i.startswith('PackLean') and i not in mods)
    mains = [i for i in mods[ROOT]['imps'] if i.endswith('Main')]
    covered = set().union(*(lean150.closure(mods, [m]) for m in mains))
    rest = [i for i in mods[ROOT]['imps'] if i.startswith('PackLean') and i not in covered]
    shards = [{'id': k, 'mods': [m], 'procs': 3} for k, m in enumerate(mains)]
    shards.append({'id': len(shards), 'mods': rest, 'procs': 3})
    res = {'modules': {m: mods[m] for m in need}, 'missing': missing, 'shards': shards, 'mem': mem_from_log(lean_dir)}
    json.dump(res, open(out, 'w'))
    print(json.dumps({'modules': len(need), 'missing': missing[:5], 'mains': len(mains), 'shards': len(shards),
                      'other_modules_of_All': rest}))


def build(lean_dir, plan_file, which, procs=3, deadline=None):
    P = json.load(open(plan_file))
    mem = P.get('mem', {})
    lean150.mem_need = lambda m: mem.get(m, 3500)
    if which == 'assemble':
        d = os.path.join(lean_dir, 'PackLean', 'Review232'); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'Check.lean'), 'w', encoding='utf-8').write(check_source())
        P['modules'][CHECK] = {'path': 'PackLean/Review232/Check.lean', 'imps': [ROOT], 'bytes': 0, 'heavy': False}
        mem[CHECK] = mem.get(ROOT, 20000)
        P['shards'].append({'id': len(P['shards']), 'mods': [CHECK], 'procs': procs})
        which = str(len(P['shards']) - 1)
        plan_file = plan_file + '.assemble.json'; json.dump(P, open(plan_file, 'w'))
    return lean150.build(lean_dir, plan_file, which, procs, deadline)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'plan': plan(os.path.abspath(a[1]), a[2])
    elif a[0] == 'check': print(check_source())
    elif a[0] == 'build':
        procs = int(a[a.index('--procs') + 1]) if '--procs' in a else 3
        dl = float(a[a.index('--deadline') + 1]) if '--deadline' in a else None
        sys.exit(build(os.path.abspath(a[1]), a[2], a[3], procs, dl))
