"""Re-symmetrize the records whose packing changed (the weekly review, docs/WEEKLY_REVIEW.md; run from the repository root).

usage: python3 scripts/resymmetrize.py IDS.txt [PROCS]   (IDS.txt: one record id per line, e.g. cubincub_n05)
For each record id: drop a symmetric version made from an earlier packing (from_source_hash differs), then run
scripts/symmetrize.py's run() on the current record; if pieces moved, write records/symmetric/<p>/<id>.json and check
it with the record's own checkers (Platonic: verify.py + certify_exact.py; others: verify_general.py +
certify_general.py), keeping it only if VALID and CERTIFIED. Prints one JSON line per record."""
import json, os, sys, subprocess, multiprocessing as mp
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, 'scripts')); sys.path.insert(0, os.path.join(ROOT, 'src'))


def one(rid):
    import engine, symmetrize
    p = rid.rsplit('_n', 1)[0]
    fn = os.path.join(ROOT, 'records', p, rid + '.json')
    out = os.path.join(ROOT, 'records', 'symmetric', p, rid + '.json')
    res = {'record': rid}
    if not os.path.exists(fn): res['skip'] = 'no record'; return res
    rec = json.load(open(fn)); h = (rec.get('source') or {}).get('hash')
    if os.path.exists(out):
        old = json.load(open(out))
        if old.get('symmetrized', {}).get('from_source_hash') == h: res['skip'] = 'current'; return res
        for ext in ('.json', '.verify.txt', '.certify.txt'):
            f = out[:-5] + ext
            if os.path.exists(f): os.remove(f)
        res['removed_stale'] = True
    try:
        r, geo, C, Rs, b, a, moved = symmetrize.run(fn)
    except Exception as e:
        res['error'] = f'{type(e).__name__}: {e}'[:200]; return res
    res['moved'] = len(moved); res['group'] = [b['packing_group'], a['packing_group']]; res['sym'] = [b['symmetric_pieces'], a['symmetric_pieces']]
    if not moved: return res
    os.makedirs(os.path.dirname(out), exist_ok=True)
    symmetrize.write(r, geo, C, Rs, b, a, out, os.path.relpath(fn, ROOT))
    plat = engine.FAM[p] == 'platonic'
    chk = [('verify.txt', ['verify.py'] if plat else ['verify_general.py'], 'VALID'),
           ('certify.txt', ['certify_exact.py'] if plat else ['certify_general.py'], 'CERTIFIED')]
    ok = True
    for ext, cmd, word in chk:
        try:
            pr = subprocess.run(['python3', os.path.join(ROOT, cmd[0]), out], capture_output=True, text=True, timeout=3600, cwd=ROOT)
            txt = pr.stdout + pr.stderr
        except subprocess.TimeoutExpired:
            txt = 'TIMEOUT'
        open(out[:-5] + '.' + ext, 'w').write(txt)
        good = (('\n' + word) in ('\n' + txt)) and ('NOT ' + word) not in txt and ('IN' + word) not in txt
        ok = ok and good
    if not ok:
        for e in ('.json', '.verify.txt', '.certify.txt'):
            f = out[:-5] + e
            if os.path.exists(f): os.remove(f)
        res['dropped'] = 'checker failed'
    else:
        res['written'] = True
    return res


if __name__ == '__main__':
    ids = [x.strip() for x in open(sys.argv[1]) if x.strip()]
    procs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    with mp.Pool(procs) as pool:
        for r in pool.imap_unordered(one, ids):
            print(json.dumps(r), flush=True)
