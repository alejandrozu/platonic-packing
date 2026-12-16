"""Platonic symmetry statistics from scratch (the weekly review, docs/WEEKLY_REVIEW.md): for every Platonic record, the
pieces on symmetric placements in the record and in its symmetric version (if any); the per-problem table of
docs/SYMMETRY.md sums these. Run from the repository root: python3 scripts/symmetry_stats.py [PROCS] > out.json"""
import json, os, sys, glob, multiprocessing as mp
ROOT = os.getcwd(); sys.path.insert(0, os.path.join(ROOT, 'scripts')); sys.path.insert(0, os.path.join(ROOT, 'src'))
def one(fn):
    import symmetrize
    r, C, Rs = symmetrize.load(fn); geo = symmetrize.Geo(r['piece'], r['container'])
    b = symmetrize.measure(geo, C, Rs)
    p = os.path.basename(os.path.dirname(fn)); sf = os.path.join(ROOT, 'records', 'symmetric', p, os.path.basename(fn))
    s = json.load(open(sf))['symmetrized'] if os.path.exists(sf) else None
    return {'problem': p, 'n': r['n'], 'before': b['symmetric_pieces'], 'after': s['after']['symmetric_pieces'] if s else b['symmetric_pieces'],
            'changed': int(bool(s)), 'grew': int(bool(s) and s['after']['packing_group'] > s['before']['packing_group']),
            'sym_before_field': s['before']['symmetric_pieces'] if s else None}
if __name__ == '__main__':
    import engine
    fs = []
    for p in engine.PID:
        if engine.FAM[p] != 'platonic': continue
        fs += sorted(glob.glob(os.path.join(ROOT, 'records', p, f'{p}_n[0-9][0-9].json')) + glob.glob(os.path.join(ROOT, 'records', p, f'{p}_n100.json')))
    with mp.Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as pool:
        json.dump(list(pool.imap_unordered(one, fs, chunksize=8)), sys.stdout)
