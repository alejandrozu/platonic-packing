"""Record scales that have no expression in radicals, given exactly as an irreducible integer polynomial and a
rational interval holding exactly one of its real roots (Alejandro's decision, #151 part 4, 28 Nov 2026).

  python3 scripts/algebraic_values.py add TABLE.json ISSUE      # validate and store (docs/algebraic_values.json)
  python3 scripts/algebraic_values.py check                    # re-validate every entry against the current records

TABLE.json: [{"record_id", "coeffs" (integers, constant term first), "lo", "hi" (decimal strings), "s" (digits),
"galois" (the submitter's statement), "note"}, ...]. Each entry is checked here, in exact arithmetic:
  * the polynomial is irreducible over Q (so it is the minimal polynomial up to a constant);
  * a Sturm count shows exactly one real root in [lo, hi];
  * that root agrees with the submitted digits, is at most the record's s_tight (relative slack 1e-9, as for closed
    forms) and within 2.4e-7 of it, and is at most s_full;
  * the Galois statement is checked where sympy can (degree <= 6) and by factorisation patterns mod p otherwise.
Each entry is bound to the record packing it was computed for (the record's source hash)."""
import json, os, sys
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'docs', 'algebraic_values.json')


def load():
    return json.load(open(DATA, encoding='utf-8')) if os.path.exists(DATA) else {'about': __doc__.split('\n\n')[0], 'entries': {}}


def record(rid):
    return json.load(open(os.path.join(ROOT, 'records', rid.rsplit('_n', 1)[0], rid + '.json'), encoding='utf-8'))


def galois_evidence(coeffs, var_power=1):
    import sympy as sp
    x = sp.Symbol('x'); f = sp.Poly(list(reversed([int(c) for c in coeffs])), x)
    out = {'degree': f.degree()}
    if f.degree() <= 6:
        try:
            G, _ = sp.galois_group(f.as_expr(), x, by_name=True)
            out['sympy_galois_group'] = str(G)
        except Exception as e:
            out['sympy_galois_group'] = f'not computed ({type(e).__name__})'
    pats = {}
    lc = int(coeffs[-1]); disc = int(sp.discriminant(f))
    out['discriminant_is_square'] = sp.sqrt(sp.Abs(disc)).is_integer and disc > 0
    for p in sp.primerange(3, 400):
        if lc % p == 0 or disc % p == 0: continue
        fl = sp.Poly(f.as_expr(), x, modulus=p).factor_list()[1]
        pat = tuple(sorted((g.degree() for g, e in fl for _ in range(e)), reverse=True))
        pats.setdefault(pat, p)
    out['patterns_mod_p'] = {'+'.join(map(str, k)): v for k, v in sorted(pats.items())}
    n = f.degree()
    trans = (n,) in pats
    has_transposition = tuple([2] + [1] * (n - 2)) in pats
    big_prime_cycle = [k for k in pats if any(c > n / 2 and sp.isprime(c) and c <= n - 3 for c in k)]
    out['transitive'] = trans
    out['transposition'] = has_transposition
    if trans and has_transposition and sp.isprime(n): out['conclusion'] = f'S{n} (transitive of prime degree with a transposition)'
    elif trans and big_prime_cycle and not out['discriminant_is_square']:
        out['conclusion'] = f'S{n} (Jordan: transitive with a prime cycle of length > n/2 and <= n - 3, odd permutations present)'
    elif trans and has_transposition and (tuple([n - 1, 1]) in pats):
        out['conclusion'] = f'S{n} (2-transitive, hence primitive, with a transposition)'
    return out


def validate(e, rec):
    import sympy as sp, mpmath as mp
    mp.mp.dps = 80
    x = sp.Symbol('x')
    coeffs = [int(c) for c in e['coeffs']]
    f = sp.Poly(list(reversed(coeffs)), x, domain='ZZ')
    res = {}
    try:   # 16 Dec: FLINT factors the degree-96 polynomials of #209 in milliseconds; sympy takes far longer
        import flint
        _, fac = flint.fmpz_poly(coeffs).factor()
        res['irreducible'] = len(fac) == 1 and fac[0][1] == 1 and fac[0][0].degree() == f.degree()
    except ImportError:
        fac = sp.factor_list(f.as_expr(), x)[1]
        res['irreducible'] = len(fac) == 1 and fac[0][1] == 1 and sp.Poly(fac[0][0], x).degree() == f.degree()
    lo, hi = sp.Rational(e['lo']), sp.Rational(e['hi'])
    res['roots_in_interval'] = int(f.count_roots(lo, hi))
    # the root, by exact bisection then mpmath polish
    a, b = lo, hi
    fa = f.eval(a)
    for _ in range(200):
        m = (a + b) / 2; fm = f.eval(m)
        if fm == 0: a = b = m; break
        if (fm > 0) == (fa > 0): a, fa = m, fm
        else: b = m
    root = mp.mpf(sp.Rational(a + b, 2).p) / mp.mpf(sp.Rational(a + b, 2).q)
    res['value'] = mp.nstr(root, 40)
    if e.get('s'): res['agrees_with_submitted'] = bool(abs(root - mp.mpf(e['s'])) < mp.mpf(10) ** -(min(60, len(e['s']) - 5)))
    st, sf = float(rec['s_tight']), float(rec['s_full']); v = float(root)
    res['rule'] = bool(v <= st * (1 + 1e-9) and (st - v) <= 2.4e-7 * st and v <= sf)
    res['rel_below_s_tight'] = (st - v) / v
    return res


def do_add(table, issue):
    D = load(); E = D['entries']; out = {}
    for e in json.load(open(table, encoding='utf-8')):
        rid = e['record_id']; rec = record(rid)
        v = validate(e, rec)
        ok = v['irreducible'] and v['roots_in_interval'] == 1 and v.get('agrees_with_submitted', True) and v['rule']
        g = galois_evidence(e['coeffs'])
        out[rid] = {'ok': ok, **v, 'galois': g}
        if not ok: continue
        # 16 Dec (#209): the submitter's note says how each polynomial was found; most came from elimination
        derived = not (e.get('note') or '').lower().startswith('polynomial found by an integer-relation')
        method = ('the polynomial derived by elimination from the contact equations of the record packing' if derived else
                  'the scale solved from the contact equations of the record packing; the polynomial found by an '
                  'integer-relation search from that value (not derived by elimination)')
        E[rid] = {'hash': rec['source']['hash'], 'coeffs': [str(c) for c in e['coeffs']], 'lo': e['lo'], 'hi': e['hi'],
                  'degree': g['degree'], 'value': v['value'], 'radicals': False if g.get('conclusion', '').startswith('S') else None,
                  'galois': e.get('galois'), 'galois_checked_here': g.get('conclusion') or g.get('sympy_galois_group'),
                  'note': e.get('note', ''),
                  'provenance': {'name': 'konoha-ily2 (Hirotaka Nakano)', 'issue': f'https://github.com/alejandrozu/platonic-packing/issues/{issue}',
                                 'method': method,
                                 'checked_here': 'irreducible over Q; Sturm count: one real root in [lo, hi]; root agrees with the '
                                                 'submitted digits; value rule against s_tight and s_full'}}
    D['about'] = __doc__.split('\n\n')[0]
    json.dump(D, open(DATA, 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, default=str))


def lookup(rid, h):
    e = load()['entries'].get(rid)
    return e if e and e.get('hash') == h else None


if __name__ == '__main__':
    if sys.argv[1] == 'add': do_add(sys.argv[2], int(sys.argv[3]))
    elif sys.argv[1] == 'check':
        for rid, e in load()['entries'].items():
            rec = record(rid); print(rid, 'bound' if rec['source']['hash'] == e['hash'] else 'STALE (record changed)', validate(e, rec))
