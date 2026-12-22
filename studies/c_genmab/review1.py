"""Independent rebuild of the Genmab royalty test, from the extraction CSVs only. Does not import the test's code.
Run from the project root: .venv/Scripts/python -I -X utf8 studies/c_genmab/review1.py"""
import csv, datetime as dt, pathlib
H = pathlib.Path(__file__).resolve().parent; X = H / 'extraction'
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
day = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[5]) - 1          # quarter -> running number
qs = lambda n: f'{n // 4}Q{n % 4 + 1}'
ROY = {qi(r['quarter']): (float(r['darzalex_royalty_m']), r['currency'], day(r['results_date'])) for r in rd(X / 'genmab_reported.csv')}
JNJ = {qi(r['quarter']): (float(r['darzalex_ww_usd_m']), day(r['jnj_results_date'])) for r in rd(X / 'jnj_darzalex.csv')}
FX = {qi(r['quarter']): float(r['avg_usd_dkk']) for r in rd(X / 'usd_dkk.csv')}
GUIDE = [(day(r['given_on']), int(r['year']), float(r['midpoint_m']), r['currency']) for r in rd(X / 'genmab_guidance.csv') if r['midpoint_m']]
STEPS = [(0, .12), (750, .01), (1500, .03), (2000, .02), (3000, .02)]     # extra rate added above each threshold
owed = lambda ytd: sum(add * max(0, ytd - at) for at, add in STEPS)
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']


def rebuild(roy=ROY, guide=GUIDE):
    out = []
    for q in range(qi('2016Q2'), qi('2026Q3') + 1):
        act, cur, rep = roy[q]; sales, fd = JNJ[q]
        def r(k):                                       # royalty of quarter k in q's currency, if public by fd
            if k not in roy or roy[k][2] > fd: return None
            return roy[k][0] / FX[k] if (roy[k][1], cur) == ('DKK', 'USD') else roy[k][0]
        def t(k):
            y0 = k - k % 4
            if y0 not in JNJ: return None
            before = sum(JNJ[j][0] for j in range(y0, k)); return owed(before + JNJ[k][0]) - owed(before)
        fx = lambda k: FX[q] / FX[k] if cur == 'DKK' else 1
        d = dict(q=q, act=act, lead=(rep - fd).days, fd=fd, inputs=[])
        d['form'] = r(q - 1) / t(q - 1) * t(q) * fx(q - 1)
        d['nobands'] = r(q - 1) / JNJ[q - 1][0] * sales * fx(q - 1)
        a, b, c, e = r(q - 1), r(q - 4), r(q - 5), r(q - 8)
        d['S_last'] = a; d['S_yearago'] = b; d['S_growth'] = b * a / c if b and c else None; d['S_avg2y'] = (b + e) / 2 if b and e else None
        d['S_guid'] = None
        if q % 4 == 3:
            g = [z for z in sorted(guide) if z[0] <= fd and z[1] == q // 4 and z[3] == cur]
            if g: d['S_guid'] = g[-1][2] - r(q - 1) - r(q - 2) - r(q - 3); d['gdate'] = g[-1][0]
        out.append(d)
    return out


err = lambda d, c: abs(d[c] / d['act'] - 1) * 100
out23 = lambda d: not 2020 <= d['q'] // 4 <= 2023
last8 = lambda d: d['q'] >= qi('2024Q4')
SEEN = {qi(s) for s in ('2025Q1', '2025Q2', '2025Q3', '2026Q1', '2026Q2', '2026Q3')}
mean = lambda v: sum(v) / len(v)


def hardest(P, pick=lambda d: out23(d) and not last8(d)):
    S = [d for d in P if pick(d) and all(d[s] is not None for s in SIMPLE)]
    m = {s: round(mean([err(d, s) for d in S]), 2) for s in SIMPLE}; return min(m, key=m.get), m, len(S)


def setbar(P, like=False, hard=None):
    h = hard or hardest(P)[0]; g = [d for d in P if out23(d) and d['S_guid'] is not None]
    gg = [d for d in g if d[h] is not None]
    a, b = mean([err(d, 'S_guid') for d in (gg if like else g)]), mean([err(d, h) for d in gg])
    for d in P: d['bar'] = d['S_guid'] if a < b and d['S_guid'] is not None else d[h]
    return f'bar in guided quarters: {"guidance" if a < b else h}', round(a, 2), round(b, 2), len(gg if like else g), len(gg)


def rec(P, pick=lambda d: True, f='form', s='bar'):
    S = [d for d in P if pick(d) and d[s] is not None]
    return f"{sum(err(d, f) < err(d, s) and d['lead'] > 0 for d in S)}/{len(S)} {mean([err(d, f) for d in S]):.2f} v {mean([err(d, s) for d in S]):.2f}" if S else '-'


VIEWS = {'outside': out23, 'last 8': last8, 'outside before last 8': lambda d: out23(d) and not last8(d), 'outside unseen': lambda d: out23(d) and d['q'] not in SEEN,
         'last 8 unseen': lambda d: last8(d) and d['q'] not in SEEN, 'all': lambda d: True, '2020-23': lambda d: not out23(d)}
def show(name, P, s='bar', keep=lambda d: True): print(f'{name:44}' + ' | '.join(f'{v}: {rec(P, lambda d: k(d) and keep(d), s=s)}' for v, k in list(VIEWS.items())[:4]))


if __name__ == '__main__':
    P = rebuild(); print('hardest', hardest(P)); print('bar choice as run (guidance, simple, n, n)', setbar(P))
    print('\n1. MISMATCHES against periods.csv'); n = bad = 0
    for d, o in zip(P, rd(H / 'periods.csv'), strict=True):
        assert qs(d['q']) == o['quarter']
        for mine, theirs in dict(act='actual', form='form', nobands='no bands', bar='bar', S_guid='S_guid', lead='lead', **{s: s for s in SIMPLE}).items():
            n += 1; a, b = d[mine], o[theirs]
            if (a is None) != (b == '') or a is not None and abs(a - float(b)) > 1e-4 * max(1, abs(a)): bad += 1; print('  differs', o['quarter'], mine, a, b)
    print(f'  {n} values compared, {bad} differ')
    print('2. TIMING: last royalty public by J&J day', all(ROY[d['q'] - 1][2] <= d['fd'] for d in P), '; guidance dated by J&J day', all(d['gdate'] <= d['fd'] for d in P if d['S_guid'] is not None),
          '; quarter over by J&J day', all(dt.date(d['q'] // 4 + (d['q'] % 4 == 3), (d['q'] % 4 * 3 + 3) % 12 + 1, 1) <= d['fd'] for d in P), '; shortest lead', min(d['lead'] for d in P))
    print('3. HEADLINE AS RUN')
    for v, k in VIEWS.items(): print(f'  {v:24} bar {rec(P, k):28}' + ' '.join(f'{s} {rec(P, k, s=s)};' for s in SIMPLE + ['S_guid']))
    print('  no bands outside', rec(P, out23, 'nobands'), '; form v no bands outside', rec(P, out23, s='nobands'), '; last 8', rec(P, last8, s='nobands'))
    B = rebuild(); print('\n4. LIKE-FOR-LIKE GUIDANCE BAR (guidance, simple, n, n)', setbar(B, like=True))
    for v, k in VIEWS.items(): print(f'  {v:24}', rec(B, k))
    for nm, Z in (('as run', P), ('like for like', B)):
        W = [(round(err(d, 'bar') - err(d, 'form'), 2), qs(d['q'])) for d in Z if d['bar'] is not None]
        print(f'  {nm}: losses', [w for w in W if w[0] <= 0], '; wins under 0.5 pt', [w for w in W if 0 < w[0] < .5], '; under 1 pt', [w for w in W if .5 <= w[0] < 1])
    print('\n5. FRAGILITY (like-for-like bar unless said)')
    show('like for like', B); show('without 2016Q2, 2016Q3 (sales not public)', B, keep=lambda d: d['q'] > qi('2016Q3'))
    show('  same, against S_last', B, 'S_last', lambda d: d['q'] > qi('2016Q3'))
    show('actuals from 2018Q4 on', B, keep=lambda d: d['q'] >= qi('2018Q4')); show('every input too: from 2020Q1 on', B, keep=lambda d: d['q'] >= qi('2020Q1'))
    show('without 2017Q3 and 2018Q4 (new bands)', B, keep=lambda d: d['q'] not in (qi('2017Q3'), qi('2018Q4')))
    for s in SIMPLE + ['S_guid']: show(f'bar = {s} everywhere', B, s)
    for d in B: d['best'] = min((d[s] for s in SIMPLE + ['S_guid'] if d[s] is not None), key=lambda v: abs(v - d['act']))
    show('bar = best of all five, by hindsight', B, 'best')
    print('  hardest re-chosen on the last 8:', hardest(B, last8))
    R = dict(ROY); R[qi('2023Q4')] = (3265.0, *ROY[qi('2023Q4')][1:]); Z = rebuild(R); print('  2023Q4 as 3,265: hardest', hardest(Z)[0], setbar(Z, True)); show('2023Q4 = 3,265', Z)
    for a, b in zip(B, Z):
        if a['form'] != b['form'] or a['act'] != b['act']: print('   ', qs(a['q']), f"form miss {err(a, 'form'):.2f} -> {err(b, 'form'):.2f}")
    Z = rebuild(guide=[(g[0], g[1], 2885.0 if g[2] == 3000 else g[2], g[3]) for g in GUIDE]); print('  2019 guidance 2,885:', setbar(Z, True)); show('2019 guidance = 2,885', Z)
    print('\n6. FORM MISS BY QUARTER (signed %)', ' '.join(f"{qs(d['q'])} {(d['form'] / d['act'] - 1) * 100:+.1f}" for d in P))
    print('guided:', ' '.join(f"{qs(d['q'])} guid {d['S_guid']:.0f} ({(d['S_guid'] / d['act'] - 1) * 100:+.1f}) form {(d['form'] / d['act'] - 1) * 100:+.1f}" for d in P if d['S_guid'] is not None))
