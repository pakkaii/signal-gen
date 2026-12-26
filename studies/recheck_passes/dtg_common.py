"""Grading for dom_tvs.py and geely.py, as fixed in lists/*.md. P: one row per scored period with quarter, actual, out (outside 2020-23), form and the rivals."""
import numpy as np, pandas as pd
TIE = 1e-9
def miss(d, c): return (d[c] / d.actual - 1).abs() * 100
def rec(d, a, b):
    """a against b on the periods where both exist: wins, periods, periods where they differ, average misses"""
    d = d.dropna(subset=[a, b]); x, y = miss(d, a), miss(d, b); return dict(w=int((x < y - TIE).sum()), n=len(d), differ=int((d[a] / d[b] - 1).abs().gt(TIE).sum()), a=x.mean(), b=y.mean())
def grade(d, a, b):
    d = d.sort_values('i'); o, l = rec(d, a, b), rec(d.tail(8), a, b)
    if o['n'] < 12: return 'too few'
    if o['w'] >= .7 * o['n'] and l['w'] >= 5 and o['a'] < o['b'] - TIE and l['a'] < l['b'] - TIE: return 'worth building'
    return 'caution' if o['a'] <= .9 * o['b'] and o['w'] >= .5 * o['n'] else 'skip'
ORDER = ['skip', 'too few', 'caution', 'worth building']
def hardest(d, a, names):
    r = {s: rec(d, a, s) for s in names}; return min(names, key=lambda s: r[s]['b'] / r[s]['a'])      # same as the smallest miss when every period exists
def both(d, a, names):
    """hardest over all counted periods, and the study's way (before the last 8); the lower grade counts"""
    d = d.sort_values('i'); h1, h2 = hardest(d, a, names), hardest(d.iloc[:-8], a, names); g1, g2 = grade(d, a, h1), grade(d, a, h2); return h1, g1, h2, g2, min(g1, g2, key=ORDER.index)
def views(P): d = P[P.out]; return {'all counted': d, 'last 8': d.tail(8), '2024 on': d[d.quarter >= '2024']}
def cell(r): return f"{r['w']:>3}/{r['n']:<3}{r['a']:6.2f} v{r['b']:7.2f}" + (f" ({r['w']}/{r['differ']} no ties)" if r['differ'] < r['n'] else '')
def table(P, a, names, label, title):
    print(f'\n== {title}: {label[a]} against each\n{"":66}' + ''.join(f'{v:>25}' for v in views(P)) + '   grade')
    for s in sorted(names, key=lambda s: rec(P[P.out], a, s)['b']): print(f'{s:11}{label[s]:55}' + ''.join(f'{cell(rec(d, a, s)):>25}' for d in views(P).values()) + '   ' + grade(P[P.out], a, s))
def report(P, A, B, label, extra={}, drops={}):
    P = P.reset_index(drop=True); P['i'] = P.index; d = P[P.out]
    assert P[['form'] + A].notna().all().all(), P[['quarter'] + A][P[A].isna().any(axis=1)]
    table(P, 'form', A, label, 'GRADE A, forecasts without the signal'); table(P, 'form', B, label, 'GRADE B, shorter forms')
    if extra: table(P, 'form', list(extra), label | extra, 'shown only, not counted')
    sets = {'grade A': A, **{f'grade A without {n}': [s for s in A if s not in x] for n, x in drops.items()}, 'grade B': B}; print()
    for n, x in sets.items():
        h1, g1, h2, g2, g = both(d, 'form', x); print(f'{n}: hardest on all counted periods {h1} ({label[h1]}) -> {g1}; hardest before the last 8 {h2} ({label[h2]}) -> {g2}; COUNTS: {g.upper()}')
    best = min(B, key=lambda s: miss(d.dropna(subset=B), s).mean()); table(P, best, A, label, 'ALSO SHOWN, best shorter form'); print(f'best shorter form {best} against no-signal forecasts: {both(d, best, A)}')
    print('\nevery form against the hardest no-signal forecast (its own hardest, same rule):')
    for s in ['form'] + B: h1, g1, h2, g2, g = both(d, s, A); print(f'{label[s]:40} v {label[h1]:42}' + ''.join(f'{cell(rec(e, s, h1)):>25}' for e in views(P).values()) + f'   {g}')
    for n, x in {'grade A': A, **{f'grade A without {n}': [s for s in A if s not in y] for n, y in drops.items()}}.items():
        for f in ['form'] + B:
            res = [(q, both(d[d.quarter != q], f, x)) for q in d.quarter]; c = pd.Series([r[1][4] for r in res]).value_counts().to_dict()
            print(f'leave one period out, {n}, {label[f]}: {c}', {q: r[4] for q, r in res if r[4] != both(d, f, x)[4]})
    sh = d[['quarter', 'actual']].copy(); hA, hB = hardest(d, 'form', A), hardest(d, 'form', B)
    for s in dict.fromkeys(['form', best, hB, hA]): sh[s + ' %'] = (d[s] / d.actual - 1) * 100
    print('\nerror of each forecast, % of actual (counted periods)\n' + sh.round(2).to_string(index=False))
    return P
