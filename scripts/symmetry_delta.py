"""Changes to the symmetry statistics from re-symmetrizing the records whose packing changed (the weekly review,
docs/WEEKLY_REVIEW.md; run from the repository root):
python3 scripts/symmetry_delta.py IDS.txt RESYM_LOG.jsonl BASE_COMMIT [PROCS] > delta.json
RESYM_LOG.jsonl is the output of scripts/resymmetrize.py; BASE_COMMIT the main commit before the records changed.
For each record: old = the record and its symmetric version at BASE_COMMIT; new = the current record (resym log) and its
current symmetric version. Pieces on symmetric placements are measured with scripts/symmetrize.py's measure()."""
import json, os, sys, subprocess, tempfile, multiprocessing as mp
import numpy as np
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, 'scripts')); sys.path.insert(0, os.path.join(ROOT, 'src'))


def git_json(commit, path):
    r = subprocess.run(['git', 'show', f'{commit}:{path}'], capture_output=True, text=True, cwd=ROOT)
    return json.loads(r.stdout) if r.returncode == 0 else None


def moves(a, b):
    return sum(1 for x, y in zip(a['pieces'], b['pieces']) if np.abs(np.array(x, float) - np.array(y, float)).max() > 1e-9)


def one(args):
    rid, log, base = args
    import symmetrize
    p = rid.rsplit('_n', 1)[0]
    rp, sp = f'records/{p}/{rid}.json', f'records/symmetric/{p}/{rid}.json'
    old_rec, old_sym = git_json(base, rp), git_json(base, sp)
    out = {'record': rid, 'problem': p}
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump(old_rec, f); tmp = f.name
    try:
        r, C, Rs = symmetrize.load(tmp)
        geo = symmetrize.Geo(r['piece'], r['container'])
        ob = symmetrize.measure(geo, C, Rs)
    finally:
        os.remove(tmp)
    out['old_before'] = ob['symmetric_pieces']
    out['old_after'] = old_sym['symmetrized']['after']['symmetric_pieces'] if old_sym else ob['symmetric_pieces']
    out['old_changed'] = int(bool(old_sym)); out['old_moves'] = moves(old_sym, old_rec) if old_sym else 0
    out['old_group_grew'] = int(bool(old_sym) and old_sym['symmetrized']['after']['packing_group'] > old_sym['symmetrized']['before']['packing_group'])
    new_sym = json.load(open(sp)) if os.path.exists(sp) else None
    out['new_before'] = log['sym'][0]
    out['new_after'] = new_sym['symmetrized']['after']['symmetric_pieces'] if new_sym else log['sym'][0]
    out['new_changed'] = int(bool(new_sym)); out['new_moves'] = log.get('moved', 0) if new_sym else 0
    out['new_group_grew'] = int(bool(new_sym) and new_sym['symmetrized']['after']['packing_group'] > new_sym['symmetrized']['before']['packing_group'])
    return out


if __name__ == '__main__':
    ids = [x.strip() for x in open(sys.argv[1]) if x.strip()]
    logs = {}
    for line in open(sys.argv[2]):
        d = json.loads(line); logs[d['record']] = d
    base = sys.argv[3]; procs = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    todo = [(r, logs[r], base) for r in ids if r in logs and not logs[r].get('skip')]
    with mp.Pool(procs) as pool:
        res = list(pool.imap_unordered(one, todo, chunksize=8))
    json.dump(res, sys.stdout)
