"""Independent Lean build of the proofs submitted in #150 (packing-optimality-certificates v1.0.0, commit 57aa64bd).

The project has about 3,950 modules in the import closure of PackLean.Formal.N2All; the `decide +kernel` certificate
checks take about 410 CPU hours. This script compiles modules directly with the pinned `lean` binary (no Lake build
graph), so that the heavy modules can be spread over many machines and the results assembled:

  python3 lean150.py plan   LEAN_DIR OUT.json [BUILT.txt]   # import graph, heavy modules, shards (skips BUILT)
  python3 lean150.py build  LEAN_DIR PLAN.json SHARD|assemble [--procs P] [--deadline SECONDS]

`build` compiles the import closure of the shard's modules (or, for `assemble`, of the whole project plus the review's
own check file) in dependency order, skipping modules whose .olean is already present (downloaded from the shards of
this review), with P processes at a time. Each module is compiled as `lean -R LEAN_DIR -o X.olean -i X.ilean X.lean`
with LEAN_PATH set to the project's build directory and, where Mathlib is imported, the package build directories.
It writes build_log.jsonl (module, status, wall seconds, peak memory) and built.txt, and exits 1 if anything failed.

No step trusts the submission: the modules are compiled from the sources at the reviewed commit (whose SHA-256 sums
the workflow checks first), and the kernel checks every proof while compiling. The assembly prints the axioms of the
nineteen main theorems and of n2_all, and checks that n2_all has exactly the type of the claims in Formal/Spec.lean.
"""
import json, os, re, subprocess, sys, time, heapq

# CPU hours per case on the authors' machine (manuscript Table 8); cases without a figure get a small default.
CASE_HOURS = {'D44.Dodindod': 140, 'D44.Cubindod': 83, 'D44.Icoinico': 40, 'D44.Octinoct': 7, 'D28.Cub': 22, 'D40': 19,
              'D16.OctDod': 16, 'D30X.Oct': 15, 'D16.DodIco': 10, 'D30X.Cub': 9, 'D30': 8, 'D31': 7, 'D28.Ico': 6,
              'D16.IcoCub': 0.8, 'D16.IcoOct': 0.8, 'D16.IcoDod': 0.8, 'D16.CubOct': 0.5, 'D30S3': 3, 'DODINTET': 24,
              'A9q': 22, 'P1k': 3,   # the revision (v1.1.0), lean/README.md "Added in v1.1.0"
              'A15': 17, 'A12': 12}  # the final version (v1.2.0, v1.3.0): fallbacks, the authors' logs give module times
# the revision (v1.1.0): the roots of the build, and whether certificate modules that import Mathlib are built in the
# shards too (the shards of the revision get the Mathlib cache)
ROOTS = os.environ.get('REVIEW150_ROOTS', 'PackLean.Formal.N2All').split(',')
ML_HEAVY = os.environ.get('REVIEW150_ML_HEAVY') == '1'
# the final version (v1.3.0): size the shards and reserve memory from the authors' build logs of v1.2.0 and v1.3.0
TIMES = os.environ.get('REVIEW150_TIMES') == '1'
CAP_HOURS = 6.5          # authors' CPU hours per shard (about 4.5 h on a 4-vCPU runner at 3 processes)
CAP_HOURS = float(os.environ.get('REVIEW150_CAP') or CAP_HOURS)   # the revision: smaller shards, more runners
WALL_HOURS = 4.4         # runner hours a shard may take (the build stops starting modules after 4.8 h)
D44_WALL = 4.0           # one-process hours in a D44 shard
CHECK = 'PackLean.Review150.Check'
# the nineteen main theorems (Formal/N2All.lean): case -> (module, theorem)
CASES = {'cubinoct': ('PackLean.Formal.CubinoctUpper', 'PackLean.Formal.Up.cubinoct_n02_proof')}
for _c, _x in [('icoincub', 'IcoCub'), ('dodinico', 'DodIco'), ('icoinoct', 'IcoOct'), ('icoindod', 'IcoDod'), ('octindod', 'OctDod'),
               ('cubinico', 'CubIco'), ('icointet', 'IcoTet'), ('cubintet', 'CubTet'), ('octintet', 'OctTet'), ('octinico', 'OctIco'),
               ('dodincub', 'DodCub'), ('dodinoct', 'DodOct'), ('tetintet', 'TetTet'), ('dodintet', 'DodTet'), ('cubindod', 'CubDodR'),
               ('icoinico', 'IcoIco'), ('dodindod', 'DodDod'), ('octinoct', 'OctOct')]:
    CASES[_c] = (f'PackLean.Formal.Cases.{_x}', f'PackLean.Formal.Cases.{_x}.{_c}_n02_proof')


REV_MODS = ['PackLean.Formal.SpecEq', 'PackLean.A9q.Main', 'PackLean.P1k.CubDodEq', 'PackLean.P1k.IcoIcoEq',
            'PackLean.P1k.DodDodEq', 'PackLean.P1k.OctOctEq', 'PackLean.Formal.Refl']
REV_AXIOMS = ['PackLean.A9q.Main.dodintet_n02_eq_proof', 'PackLean.A9q.BunX.All.okAll', 'PackLean.A9q.LocalXDone.hlocX',
              'PackLean.P1k.CubDodEq.far_eq', 'PackLean.P1k.IcoIcoEq.far_eq', 'PackLean.P1k.DodDodEq.far_eq',
              'PackLean.P1k.OctOctEq.far_eq', 'PackLean.Formal.fitsRefl_iff_fits', 'PackLean.Formal.isMinEdgeRefl_iff']

# the final version (v1.3.0, cited by the manuscript of 13 December 2026): the review's own check files, one per group
# of new theorems, so that each loads only what its theorems need
# P of A9q/RootP.lean (dodintet, degree 16 in s, even), from degree 16 down; compared with Table 2 in REPORT.md §3.1
DODINTET_P = [(16, 3212022419174560000), (14, -1587749942740395200000), (12, 191513684513999723504000),
              (10, -6794875562406821364792000), (8, 2848035453131643393585200), (6, -392458968149684910584400),
              (4, 19536539391687659435660), (2, -222091788070894190030), (0, 718173877056862801)]
SOUND = [f'PackLean.Formal.SpecSound.{v}V_{p}' for v in ('tet', 'cube', 'oct', 'ico', 'dod')
         for p in ('eq', 'ncard', 'min_dist', 'nbr', 'norm', 'centroid')] + \
        [f'PackLean.Formal.SpecSound.{v}_interior' for v in ('tet', 'cube', 'oct', 'ico', 'dod')]


def catalogue_coeffs(key):
    """the polynomial of the catalogue (docs/algebraic_values.json, the review's own computation for #150), degree 0 up"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs', 'algebraic_values.json')
    return [int(c) for c in json.load(open(f))['entries'][key]['coeffs']]


def final_check(case):
    """imports and text of the check files of the final version"""
    ax = lambda names: ''.join(f'#print axioms {x}\n' for x in names)
    if case == 'FinalRootP':
        P = lambda v: ' + '.join(f'({c} : ℝ) * {v} ^ {k}' if k else f'({c} : ℝ)' for k, c in DODINTET_P)
        return ['PackLean.A9q.RootPMain'], (
            'open PackLean.Formal\n\n'
            '/-- Review of #150 (final version): dodintet, with the polynomial of the paper written out. -/\n'
            'theorem review150_dodintet_root {s : ℝ} (ha : (84777 / 10000 : ℝ) ≤ s) (hb : s ≤ 84778 / 10000)\n'
            f'    (hP : {P("s")} = 0) :\n    IsMinEdge dod tet 2 s :=\n'
            '  PackLean.A9q.RootPMain.dodintet_n02_eq_root ha hb hP\n\n'
            'theorem review150_dodintet_unique :\n'
            f'    ∃! s : ℝ, s ∈ Set.Icc (84777 / 10000 : ℝ) (84778 / 10000) ∧ {P("s")} = 0 ∧ IsMinEdge dod tet 2 s :=\n'
            '  PackLean.A9q.RootPMain.dodintet_n02_eq_unique\n\n'
            + ax(['review150_dodintet_root', 'review150_dodintet_unique', 'PackLean.A9q.RootPMain.dodintet_n02_eq_root',
                  'PackLean.A9q.RootPMain.dodintet_n02_eq_unique']))
    if case == 'FinalTet':
        cs = catalogue_coeffs('tetintet_n02'); terms = []
        for k in range(len(cs) - 1, -1, -1):
            c = cs[k]; mon = f'{abs(c)} * s ^ {k}' if k > 1 else (f'{abs(c)} * s' if k == 1 else f'{abs(c)}')
            terms.append(mon if not terms else (' - ' if c < 0 else ' + ') + mon)
        poly = ''.join(terms)
        return ['PackLean.Formal.SpecEqTet', 'PackLean.A15.Main'], (
            '/-- Review of #150 (final version): the polynomial of `SpecEqTet.lean` is that of the catalogue. -/\n'
            f'theorem review150_tetintetP : PackLean.Formal.tetintetP = fun s : ℝ => {poly} := rfl\n\n'
            '/-- The tetintet equality has exactly the types of the claims of `Formal/SpecEqTet.lean`. -/\n'
            'theorem review150_tetintet_eq_one : PackLean.Formal.tetintet_n02_eq_one := PackLean.A15.tetintet_n02_eq_one\n\n'
            'theorem review150_tetintet_eq : PackLean.Formal.tetintet_n02_eq_root ∧ PackLean.Formal.tetintet_n02_eq_unique :=\n'
            '  PackLean.A15.tetintet_n02_eq\n\n'
            + ax(['review150_tetintet_eq_one', 'review150_tetintet_eq', 'PackLean.A15.tetintet_n02_eq_one',
                  'PackLean.A15.tetintet_n02_eq']))
    if case == 'FinalEqS0':
        t = ''
        for c in ('cubindod', 'icoinico', 'dodindod', 'octinoct'):
            t += (f'/-- Review of #150 (final version): `{c}_n02_eq_poly` of `Formal/SpecEqS0.lean`, whose polynomial is '
                  f'that of the catalogue. -/\n'
                  f'theorem review150_{c}F : PackLean.Formal.{c}F = {catalogue_coeffs(c + "_n02")} := rfl\n\n'
                  f'theorem review150_{c}_eq_poly : PackLean.Formal.{c}_n02_eq_poly :=\n'
                  f'  PackLean.Formal.Cases.EqS0.{c}_n02_eq_poly_proof\n\n')
        return ['PackLean.Formal.SpecEqS0', 'PackLean.Formal.Cases.EqS0'], t + ax(
            [f'review150_{c}_eq_poly' for c in ('cubindod', 'icoinico', 'dodindod', 'octinoct')] +
            [f'PackLean.Formal.Cases.EqS0.{c}_n02_eq_poly_proof' for c in ('cubindod', 'icoinico', 'dodindod', 'octinoct')])
    if case == 'FinalSound':
        return ['PackLean.Formal.SpecSound'], ''.join(f'#check @{x}\n' for x in SOUND) + '\n' + ax(SOUND)
    raise SystemExit('unknown case ' + case)


def checkfile(lean_dir, case):
    """the review's own check: the main theorem has exactly the type of the claim in Formal/Spec.lean; its axioms"""
    if case.startswith('Final'):
        imps, body = final_check(case)
        d = os.path.join(lean_dir, 'PackLean', 'Review150'); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, case + '.lean'), 'w').write(''.join(f'import {m}\n' for m in imps) + '\n' + body)
        return f'PackLean.Review150.{case}', imps
    if case == 'Rev':
        # the revision (v1.1.0): the dodintet equality has exactly the type of the claim in Formal/SpecEq.lean, and the
        # new theorems use only the standard axioms
        d = os.path.join(lean_dir, 'PackLean', 'Review150'); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'Rev.lean'), 'w').write(
            ''.join(f'import {m}\n' for m in REV_MODS) + '\n'
            '/-- Review of #150 (revision): the dodintet equality has exactly the type of `dodintet_n02_eq` of SpecEq.lean. -/\n'
            'theorem review150_dodintet_eq : PackLean.Formal.dodintet_n02_eq := PackLean.A9q.Main.dodintet_n02_eq_proof\n\n'
            '#print axioms review150_dodintet_eq\n' + ''.join(f'#check @{x}\n#print axioms {x}\n' for x in REV_AXIOMS))
        return 'PackLean.Review150.Rev', list(REV_MODS)
    mod, thm = CASES[case]
    d = os.path.join(lean_dir, 'PackLean', 'Review150'); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, case + '.lean'), 'w').write(
        f"import PackLean.Formal.Spec\nimport {mod}\n\n"
        f"/-- Review of #150: the main theorem has exactly the type of the claim `{case}_n02` of Formal/Spec.lean. -/\n"
        f"theorem review150_{case} : PackLean.Formal.{case}_n02 := {thm}\n\n"
        f"#print axioms review150_{case}\n#print axioms {thm}\n")
    return f'PackLean.Review150.{case}', [ 'PackLean.Formal.Spec', mod]


def strip(text):
    out, i, depth = [], 0, 0
    while i < len(text):
        if text.startswith('/-', i): depth += 1; i += 2; continue
        if depth and text.startswith('-/', i): depth -= 1; i += 2; continue
        if not depth: out.append(text[i])
        i += 1
    return re.sub(r'--[^\n]*', '', ''.join(out))


def scan(lean_dir):
    mods = {}
    for dp, dn, fn in os.walk(os.path.join(lean_dir, 'PackLean')):
        for f in fn:
            if not f.endswith('.lean'): continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, lean_dir)
            m = rel[:-5].replace(os.sep, '.')
            body = strip(open(p, encoding='utf-8').read())
            imps = []
            for line in body.splitlines():
                s = line.strip()
                if not s: continue
                if s.startswith('import '): imps += s.split()[1:]; continue
                break
            mods[m] = {'path': rel, 'imps': imps, 'bytes': os.path.getsize(p), 'heavy': 'decide +kernel' in body}
    return mods


def closure(mods, roots):
    seen, st = set(), list(roots)
    while st:
        m = st.pop()
        if m in seen or m not in mods: continue
        seen.add(m); st += [i for i in mods[m]['imps'] if i.startswith('PackLean')]
    return seen


def case_of(m):
    parts = m.split('.')
    if parts[1] in ('E3i', 'D45DT'): return 'DODINTET'
    for k in sorted(CASE_HOURS, key=len, reverse=True):
        if m.startswith('PackLean.' + k + '.') or m == 'PackLean.' + k: return k
    return None


def author_times(lean_dir):
    """seconds and peak memory (GB, where given) per module, from the authors' build logs of v1.2.0 and v1.3.0
    (lean/build_log_a15.txt, lean/build_log_eqs0.txt); used only to size the shards and reserve memory"""
    t = {}
    for f in ('build_log_a15.txt', 'build_log_eqs0.txt'):
        p = os.path.join(lean_dir, f)
        if not os.path.exists(p): continue
        for line in open(p, encoding='utf-8', errors='replace'):
            m = re.search(r'\] (PackLean\.[\w.]+): ok (\d+) s peak ([\d.]+) GB', line)
            if m: t[m[1]] = (int(m[2]), float(m[3])); continue
            m = re.search(r'(PackLean\.[\w.]+):? +exit=0,? \(?(\d+) s', line)
            if m and m[1] not in t: t[m[1]] = (int(m[2]), None)
    return t


def mathlib_closure(mods, need):
    """modules that import Mathlib, directly or through PackLean modules"""
    ml = {}
    def f(m):
        if m in ml: return ml[m]
        ml[m] = False
        r = any(i.startswith(('Mathlib', 'Batteries', 'Aesop', 'Qq', 'Plausible')) for i in mods[m]['imps']) or \
            any(f(i) for i in mods[m]['imps'] if i in mods)
        ml[m] = r; return r
    return {m for m in need if f(m)}


def plan(lean_dir, out, built_file=None):
    mods = scan(lean_dir)
    need = closure(mods, ROOTS)
    missing = sorted(i for m in need for i in mods[m]['imps'] if i.startswith('PackLean') and i not in mods)
    built = set(open(built_file).read().split()) if built_file and os.path.exists(built_file) else set()
    ml = mathlib_closure(mods, need)
    heavy = sorted(m for m in need if mods[m]['heavy'] and (ML_HEAVY or m not in ml) and m not in built)
    # cost: the case's hours shared by the bytes of its heavy modules
    tot = {}
    for m in heavy: c = case_of(m); tot[c] = tot.get(c, 0) + mods[m]['bytes']
    cost = {m: (CASE_HOURS.get(case_of(m), 1.0) * mods[m]['bytes'] / tot[case_of(m)]) for m in heavy}
    at = author_times(lean_dir) if TIMES else {}
    for m in heavy:
        if m in at: cost[m] = max(at[m][0], 30) / 3600   # the authors' hours of this module
        elif TIMES: cost[m] = min(cost[m], 1.0)            # not in the logs (A9q.RootP: about 30 s, lean/README.md)
    # memory to reserve (MB): the runners' peak, about 2.4 GB below the authors' (wave 1 of 16 Dec), plus a margin; the
    # whole peak is reserved, not only the part above the Mathlib import (a runner of wave 1 was lost reserving less)
    mem = {m: max(1000, int((at[m][1] - 2.0) * 1024)) for m in need if m in at and at[m][1]}
    # measured on runners (split.json): hours per theorem and processes per runner for the split modules
    measured = {}
    sf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'split.json')
    for rule in (json.load(open(sf)).get('rules', []) if os.path.exists(sf) else []):
        for m in heavy:
            rest = m[len(rule['prefix']):] if m.startswith(rule['prefix']) else ''
            if rest and re.match(r'^\d+(_[pq]\d+)?$', rest) and 'hours_per_theorem' in rule:
                r = blocks(open(os.path.join(lean_dir, mods[m]['path'])).read())
                measured[m] = (len(r[1]) if r else 30) * rule['hours_per_theorem'], rule.get('procs', 1)
    # this wave: heavy modules whose heavy dependencies are all built already (earlier waves)
    hs = set(m for m in need if mods[m]['heavy'] and (ML_HEAVY or m not in ml))
    ready = [m for m in heavy if not ((closure(mods, mods[m]['imps']) & hs) - built)]
    spec = json.load(open(sf)) if os.path.exists(sf) else {}
    deferred = [m for m in ready if any(m.startswith(d) for d in spec.get('defer', []))]
    ready = [m for m in ready if m not in deferred]
    if TIMES and len(heavy) <= 15:
        ready = list(heavy)   # the last few top modules, in one shard: its build compiles them in import order
    items = sorted(([m] for m in ready), key=lambda g: -cost[g[0]])
    pools = {}
    for g in items:
        if g[0] in measured: key = ('measured', measured[g[0]][1])
        else: key = ('big' if any(m.startswith('PackLean.D44.') for m in g) else 'small', None)
        pools.setdefault(key, []).append(g)
    shards = []
    for (kind, mp), gs in sorted(pools.items(), key=lambda kv: str(kv[0])):
        # measured costs are runner hours of one process: a runner does WALL_HOURS x procs of them
        # D44 modules run about one at a time (memory): their authors' hours, x 1.3, are one process's hours
        cap = WALL_HOURS * mp if kind == 'measured' else (D44_WALL if kind == 'big' else CAP_HOURS)
        procs = mp if kind == 'measured' else 3
        c_of = (lambda m: measured[m][0]) if kind == 'measured' else ((lambda m: 1.3 * cost[m]) if kind == 'big' else (lambda m: cost[m]))
        heap = []
        for g in sorted(gs, key=lambda g: -sum(c_of(m) for m in g)):
            c = sum(c_of(m) for m in g)
            if heap and heap[0][0] + c <= cap:
                load, i = heapq.heappop(heap); shards[i]['mods'] += g; shards[i]['hours'] += c
                heapq.heappush(heap, (load + c, i))
            else:
                shards.append({'mods': list(g), 'hours': c, 'procs': procs})
                heapq.heappush(heap, (c, len(shards) - 1))
    for m, (c, _) in measured.items(): cost[m] = c
    for i, s in enumerate(shards): s['id'] = i; s['hours'] = round(s['hours'], 2)
    res = {'modules': {m: mods[m] for m in need}, 'mathlib': sorted(ml), 'missing': missing, 'shards': shards,
           'heavy_left': len(heavy), 'wave_modules': len(ready), 'hours_left': round(sum(cost.values()), 1),
           'hours_wave': round(sum(cost[m] for m in ready), 1), 'built_before': len(built), 'deferred': deferred,
           'mem': mem}
    json.dump(res, open(out, 'w'))
    print(json.dumps({'modules': len(need), 'mathlib': len(ml), 'missing': missing[:5], 'heavy_left': len(heavy),
                      'wave_modules': len(ready), 'shards': len(shards), 'hours_wave': res['hours_wave'],
                      'largest_shard_h': max((s['hours'] for s in shards), default=0), 'deferred': len(deferred)}))


def lean_bin():
    for c in [os.environ.get('LEAN_BIN'), os.path.expanduser('~/.elan/toolchains/leanprover--lean4---v4.36.0-rc2/bin/lean'),
              '/opt/lean436/bin/lean']:
        if c and os.path.exists(c): return c
    return 'lean'


PLAN_MEM = {}


def mem_need(m):
    """memory to reserve for compiling m, in MB (from the runners' max_rss: D44 far segments up to 13.4 GB, other D44
    certificate modules up to 9.4 GB, the rest below 3.5 GB; far segments re-proved through the chunks 4.4 GB)"""
    if m.startswith('PackLean.D44.') and '.KR.Far' in m and re.search(r'_q\d+$', m): return 5500   # re-proved through the chunks
    if m.startswith('PackLean.D44.') and '.KR.Far' in m: return 14000
    if m.startswith('PackLean.D44.'): return 9500
    if m in PLAN_MEM: return PLAN_MEM[m]   # the final version: from the authors' peaks (plan)
    if m == 'PackLean.Review150.FinalRootP': return 12500   # loads A9q.Main
    # the revision (v1.1.0), from the authors' figures: a BunX F module 9-10 GB, loading A9q.Main about 11 GB, the
    # P1k modules 16.4 GB with two at a time
    if m.startswith('PackLean.A9q.BunX.F'): return 11000
    if m in ('PackLean.A9q.Main', 'PackLean.Review150.Rev'): return 12500
    if m.startswith('PackLean.P1k.'): return 8500
    return 3500


try:
    MEM_BUDGET = int(next(l for l in open('/proc/meminfo') if l.startswith('MemTotal')).split()[1]) // 1024 - 1200
except Exception:
    MEM_BUDGET = 14800
MEM_BUDGET = int(os.environ.get('REVIEW150_MEM_BUDGET') or MEM_BUDGET)   # mode final: the cgroup's ceiling, less a margin


def build(lean_dir, plan_file, which, procs=3, deadline=None):
    P = json.load(open(plan_file)); mods = P['modules']
    PLAN_MEM.update(P.get('mem', {}))
    if which.startswith('case:'):
        cm, imps = checkfile(lean_dir, which[5:])
        mods[cm] = {'path': cm.replace('.', '/') + '.lean', 'imps': imps, 'bytes': 0, 'heavy': False}
        roots = [cm]
    elif which == 'assemble':
        roots = list(mods) + ([CHECK] if os.path.exists(os.path.join(lean_dir, 'PackLean', 'Review150', 'Check.lean')) else [])
        if CHECK in roots:
            mods[CHECK] = {'path': 'PackLean/Review150/Check.lean', 'imps': ['PackLean.Formal.N2All', 'PackLean.Formal.Spec'],
                           'bytes': 0, 'heavy': False}
    else:
        sh = P['shards'][int(which)]; roots = sh['mods']; procs = sh.get('procs', procs)
    todo = closure(mods, roots)
    libdir = os.path.join(lean_dir, '.lake', 'build', 'lib', 'lean')
    pk = os.path.join(lean_dir, '.lake', 'packages')
    paths = [libdir] + ([os.path.join(pk, d, '.lake', 'build', 'lib', 'lean') for d in sorted(os.listdir(pk))] if os.path.isdir(pk) else [])
    env = dict(os.environ, LEAN_PATH=':'.join(paths))
    olean = lambda m: os.path.join(libdir, *m.split('.')) + '.olean'
    present = {m for m in todo if os.path.exists(olean(m))}   # compiled elsewhere (earlier waves); usable once its imports are
    deps = {m: {i for i in mods[m]['imps'] if i in todo} for m in todo}
    done = set()
    def promote():
        ch = True
        while ch:
            ch = False
            for m in present - done:
                if deps[m] <= done: done.add(m); ch = True
    log = open('build_log.jsonl', 'a'); failed = set(); running = {}
    t_end = time.time() + deadline if deadline else None
    prio = lambda m: -mods[m]['bytes'] * (50 if mods[m]['heavy'] else 1)
    lean = lean_bin(); print('lean:', lean, '| modules to build:', len(todo - present), 'of', len(todo), flush=True)
    while True:
        promote()
        ready = sorted((m for m in todo - done - present - failed - set(running.values())
                        if deps[m] <= done), key=prio)
        blocked = [m for m in todo - done - present - failed - set(running.values()) if deps[m] & failed]
        for m in blocked: failed.add(m); log.write(json.dumps({'module': m, 'status': 'skipped (a dependency failed)'}) + '\n')
        while ready and len(running) < procs and not (t_end and time.time() > t_end):
            # memory gate: start a module only if the memory reserved by the running ones leaves room for it
            used = sum(mem_need(x) for x in running.values())
            fit = [x for x in ready if not running or used + mem_need(x) <= MEM_BUDGET]
            if not fit: break
            m = fit[0]; ready.remove(m); o = olean(m); os.makedirs(os.path.dirname(o), exist_ok=True)
            err = open(o[:-6] + '.out', 'w')
            p = subprocess.Popen([lean, '-R', lean_dir, '-o', o + '.tmp', '-i', o[:-6] + '.ilean', os.path.join(lean_dir, mods[m]['path'])],
                                 env=env, stdout=err, stderr=subprocess.STDOUT, cwd=lean_dir)
            p._t0 = time.time(); p._m = m; running[p.pid] = m; running_procs[p.pid] = p
        if not running:
            break
        pid, status, ru = os.wait4(-1, 0)
        p = running_procs.pop(pid); m = running.pop(pid); o = olean(m)
        ok = os.WIFEXITED(status) and os.WEXITSTATUS(status) == 0 and os.path.exists(o + '.tmp')
        if ok: os.replace(o + '.tmp', o); done.add(m)
        else: failed.add(m)
        import hashlib
        rec = {'module': m, 'sha256': hashlib.sha256(open(o, 'rb').read()).hexdigest() if ok else None, 'status': 'ok' if ok else f'FAILED (exit {os.WEXITSTATUS(status) if os.WIFEXITED(status) else "signal %d" % os.WTERMSIG(status)})',
               'seconds': round(time.time() - p._t0, 1), 'max_rss_mb': round(ru.ru_maxrss / 1024), 'heavy': mods[m]['heavy']}
        log.write(json.dumps(rec) + '\n'); log.flush()
        print(rec, flush=True)
    promote(); left = todo - done - failed
    open('built.txt', 'w').write('\n'.join(sorted(done)) + '\n')
    print(json.dumps({'built_or_present': len(done), 'failed': len(failed), 'not_started': len(left)}), flush=True)
    return 0 if not failed and not left else 1


def blocks(text):
    """a certificate module as (header, [theorem block], tail): each block is the `set_option ... in` lines just above a
    one-line theorem proved `by decide +kernel`, and the theorem; the tail is everything after the last block (e.g. the
    theorem that chains the segments, and `end`). Returns None if anything else stands between two blocks."""
    lines = text.split('\n')
    th = [i for i, l in enumerate(lines) if l.startswith('theorem ') and l.rstrip().endswith(':= by decide +kernel')]
    if not th: return None
    starts = []
    for i in th:
        s = i
        while s > 0 and lines[s - 1].startswith('set_option ') and lines[s - 1].rstrip().endswith(' in'): s -= 1
        starts.append(s)
    for a, b in zip(th, starts[1:]):
        if any(l.strip() for l in lines[a + 1:b]): return None
    return '\n'.join(lines[:starts[0]]), [lines[s:i + 1] for s, i in zip(starts, th)], '\n'.join(lines[th[-1] + 1:])


def probe(lean_dir, mod, ks):
    """build files made of the first k theorems of `mod` (each alone, one process), to measure time and memory"""
    plan(lean_dir, 'probe_plan.json')
    P = json.load(open('probe_plan.json')); mods = P['modules']
    src = open(os.path.join(lean_dir, mods[mod]['path'])).read()
    header, bl, tail = blocks(src)
    ns = [l for l in header.split('\n') if l.startswith('namespace ')]
    names = []
    for k in ks:
        name = f'PackLean.Review150.Probe{k}'
        body = header + '\n' + '\n'.join('\n'.join(b) for b in bl[:k]) + '\n' + ('end ' + ns[0][10:] + '\n' if ns else '')
        path = f'PackLean/Review150/Probe{k}.lean'
        os.makedirs(os.path.join(lean_dir, 'PackLean', 'Review150'), exist_ok=True)
        open(os.path.join(lean_dir, path), 'w').write(body)
        mods[name] = {'path': path, 'imps': mods[mod]['imps'], 'bytes': len(body), 'heavy': True}
        names.append(name)
    print('module', mod, 'theorems', len(bl))
    P['shards'] = [{'id': 0, 'mods': names, 'procs': 1, 'hours': 0}]
    json.dump(P, open('probe_plan.json', 'w'))
    return build(lean_dir, 'probe_plan.json', '0', 1)


def split(lean_dir, spec_file, built_file=None):
    """Split slow certificate modules into parts, so that each fits a 6-hour runner job (review of #150, 29 Nov).
    For each module matching a prefix of SPEC ({"prefix": ..., "per_part": k}) and not built yet, its `decide +kernel`
    theorems go, unchanged and in order, into files M_p0, M_p1, ... with the module's own header (imports, namespace,
    open); M itself then imports its parts and keeps the rest (the theorem that chains the segments). Declarations,
    names and proofs are the same; only the files they are compiled in change. Deterministic, so every job agrees."""
    spec = json.load(open(spec_file))
    built = set(open(built_file).read().split()) if built_file and os.path.exists(built_file) else set()
    mods = scan(lean_dir); n = 0; chunks = {}
    import shutil
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lean', 'SegChunk.lean')
    if any(r.get('reprove') for r in spec['rules']):
        os.makedirs(os.path.join(lean_dir, 'PackLean', 'Review150'), exist_ok=True)
        shutil.copy(src, os.path.join(lean_dir, 'PackLean', 'Review150', 'SegChunk.lean'))
    for rule in spec['rules']:
        for m in sorted(mods):
            if not m.startswith(rule['prefix']) or not m[len(rule['prefix']):].isdigit() or m in built: continue
            path = os.path.join(lean_dir, mods[m]['path']); text = open(path).read()
            r = blocks(text)
            if r is None: raise SystemExit(f'split: {m} does not have the expected shape')
            header, bl, tail = r
            hl = header.split('\n')
            imp = [i for i, l in enumerate(hl) if l.startswith('import ')]
            ns = [l[10:].strip() for l in hl if l.startswith('namespace ')]
            k = rule['per_part']; parts = []
            if rule.get('reprove'):
                case = m.split('.')[2]
                if case not in chunks: chunks[case] = chunk_module(lean_dir, case)
                ch = chunks[case]
                bl = [b[:-1] + [reprove(b[-1], case, ch) or b[-1]] for b in bl]
                hl2 = hl[:imp[-1] + 1] + ['import PackLean.Review150.SegChunk', f"import {ch['module']}"] + hl[imp[-1] + 1:]
                header2 = '\n'.join(hl2)
            else: header2 = header
            sfx = '_q' if rule.get('reprove') else '_p'    # re-proved parts get their own names (old _p oleans stay unused)
            for j in range(0, len(bl), k):
                pm = f'{m}{sfx}{j // k}'; pp = mods[m]['path'][:-5] + f'{sfx}{j // k}.lean'
                body = header2 + '\n' + '\n'.join('\n'.join(b) for b in bl[j:j + k]) + '\n' + (f'\nend {ns[0]}\n' if ns else '')
                open(os.path.join(lean_dir, pp), 'w').write(body); parts.append(pm)
            new = hl[:imp[0]] + [f'import {pm}' for pm in parts] + hl[imp[-1] + 1:]
            open(path, 'w').write('\n'.join(new) + '\n' + tail.lstrip('\n'))
            n += 1
    print(json.dumps({'split_modules': n}))


def list_len(text):
    """number of elements of the one list literal `[ ... ]` in a chunk file, counted at bracket depth 1"""
    i = text.index(':= [') + 3; depth = 0; n = 0; seen = False
    for ch in text[i:]:
        if ch in '[(⟨{': depth += 1
        elif ch in '])⟩}':
            depth -= 1
            if depth == 0: return n + (1 if seen else 0)
        elif ch == ',' and depth == 1: n += 1; continue
        if depth >= 1 and not ch.isspace() and ch not in '[': seen = True
    raise ValueError('unterminated list')


def chunk_module(lean_dir, case):
    """PackLean/Review150/Chunks/<case>.lean: the lengths of the token chunks of D44.<case>.toks (checked by the kernel),
    the suffixes toks.drop o_c, and their two-chunk form, for runR_in2"""
    base = os.path.join(lean_dir, 'PackLean', 'D44', case)
    far = open(os.path.join(base, 'Far.lean')).read()
    line = next(l for l in far.split('\n') if l.startswith('def toks : List Tok := '))
    names = [x.strip() for x in line.split(':=', 1)[1].split('++')]
    lens = [list_len(open(os.path.join(base, 'Tok' + n[4:] + '.lean')).read()) for n in names]
    off = [sum(lens[:c]) for c in range(len(names))]
    ns = f'PackLean.Review150.{case}'
    out = [f'-- Review of #150, generated by review/150/lean150.py (chunk_module): the token chunks of D44.{case}.toks.',
           'import PackLean.Review150.SegChunk', f'import PackLean.D44.{case}.Far', '', f'namespace {ns}',
           f'open PackLean.D16 PackLean.D44.{case}', '']
    for n, L in zip(names, lens):
        out += ['set_option maxRecDepth 100000 in', f'theorem len_{n} : {n}.length = {L} := by decide']
    k = len(names)
    out.append(f'def R{k - 1:03d} : List Tok := {names[-1]}')
    for c in range(k - 2, -1, -1): out.append(f'def R{c:03d} : List Tok := {names[c]} ++ R{c + 1:03d}')
    out.append(f'theorem suf000 : toks.drop 0 = R000 := by simp only [List.drop_zero, toks, ' + ', '.join(f'R{c:03d}' for c in range(k)) + ', List.append_assoc]')
    for c in range(1, k):
        out.append(f'theorem suf{c:03d} : toks.drop {off[c]} = R{c:03d} := by')
        out.append(f'  rw [show ({off[c]} : Nat) = {off[c - 1]} + {lens[c - 1]} from rfl, ← List.drop_drop, suf{c - 1:03d}, R{c - 1:03d}, List.drop_left\' len_{names[c - 1]}]')
    for c in range(k):
        if c <= k - 3: proof = f'by rw [suf{c:03d}]; rfl'
        elif c == k - 2: proof = f'by rw [suf{c:03d}]; simp only [R{c:03d}, R{c + 1:03d}, List.append_nil]'
        else: proof = f'by rw [suf{c:03d}]; simp only [R{c:03d}, List.append_nil]'
        b = names[c + 1] if c + 1 < k else '([] : List Tok)'
        rest = f'R{c + 2:03d}' if c + 2 < k else '([] : List Tok)'
        out.append(f'theorem ab{c:03d} : toks.drop {off[c]} = {names[c]} ++ ({b} ++ {rest}) := {proof}')
    out += ['', f'end {ns}', '']
    path = os.path.join(lean_dir, 'PackLean', 'Review150', 'Chunks', case + '.lean')
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write('\n'.join(out))
    return {'names': names, 'lens': lens, 'off': off, 'module': f'PackLean.Review150.Chunks.{case}'}


SEG = re.compile(r'^theorem (r_(\d+)_(\d+)) : stEq \(runR P sbR toks (s_\d+) (\d+) (\d+)\) (s_\d+) = true := by decide \+kernel$')


def reprove(line, case, ch):
    """the same theorem, proved through the chunks (runR_in2), then `decide +kernel` inside them"""
    m = SEG.match(line)
    if not m or m.group(2) != m.group(5) or m.group(3) != m.group(6): return None
    i, j = int(m.group(5)), int(m.group(6))
    c = max(x for x in range(len(ch['off'])) if ch['off'][x] <= i)
    la = ch['lens'][c]; lb = ch['lens'][c + 1] if c + 1 < len(ch['lens']) else 0
    if not (i - ch['off'][c] <= la and j - ch['off'][c] <= la + lb): return None
    ns = f'PackLean.Review150.{case}'
    hb = f'{ns}.len_{ch["names"][c + 1]}' if c + 1 < len(ch['names']) else 'List.length_nil'
    head = line[:line.index(':= by decide +kernel')]
    return (head + f':= by\n  rw [PackLean.Review150.runR_in2 {ns}.ab{c:03d} {ns}.len_{ch["names"][c]} {hb} (by decide) (by decide) (by decide)]\n'
            '  decide +kernel')


running_procs = {}

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'plan': plan(a[1], a[2], a[3] if len(a) > 3 else None)
    elif a[0] == 'split': split(os.path.abspath(a[1]), a[2], a[3] if len(a) > 3 else None)
    elif a[0] == 'probe': sys.exit(probe(os.path.abspath(a[1]), a[2], [int(x) for x in a[3:]]))
    elif a[0] == 'build':
        procs = int(a[a.index('--procs') + 1]) if '--procs' in a else 3
        dl = float(a[a.index('--deadline') + 1]) if '--deadline' in a else None
        sys.exit(build(os.path.abspath(a[1]), a[2], a[3], procs, dl))
