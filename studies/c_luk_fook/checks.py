"""Looks taken after the first score. None of them changes the verdict rule.   checks.py > out_checks.txt"""
import io, contextlib, pathlib, types
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; m = types.ModuleType('s'); m.__file__ = str(H / 'score.py'); keep = (H / 'periods.csv').read_bytes()
with contextlib.redirect_stdout(io.StringIO()): exec(compile((H / 'score.py').read_text(encoding='utf-8'), 'score.py', 'exec'), m.__dict__)
(H / 'periods.csv').write_bytes(keep); P = {c: m.ALL[c].copy() for c in ('lf', 'css')}
def day(r): return pd.Timestamp(r.forecast)
def line(p, x, name, riv='HARD'):
    out = p.counted == 'yes'; a, b = (x - p.actual).abs(), (p[riv] - p.actual).abs(); l8 = p.index.isin(p.index[out][-8:]); print(f'  {name:58} {int((a < b)[out].sum())}/{out.sum()}  {a[out].mean():.2f} v {b[out].mean():.2f}   last 8 {int((a < b)[l8].sum())}/8   all {a.mean():.2f}')
for c, p in P.items():
    out = p.counted == 'yes'; print(f'\n#### {c}'); d = (p.HARD - p.actual).abs() - (p.form - p.actual).abs()
    print('wins and losses by less than 0.2 points:', [(h, round(x, 2)) for h, x in zip(p.half[out], d[out]) if abs(x) < .2]); print('three largest gains and losses over the rival:', [(p.half[i], round(d[i], 2)) for i in d[out].sort_values().index[[0, 1, 2, -3, -2, -1]]])
    print('1) the same formula with one stock age for every half in place of the printed days')
    for D in (60, 90, 120, 180, 240, 300, 365): line(p, p.apply(lambda r: m.formula(c, r.half, day(r), D=D)[0], axis=1), f'stock age fixed at {D} days')
    line(p, p.apply(lambda r: m.formula(c, r.half, day(r), D=np.mean([m.days(c, m.back(r.half, i)) for i in range(1, 7) if pd.notna(m.days(c, m.back(r.half, i)))]))[0], axis=1), 'average of the last six printed ages')
    line(p, p.form, 'printed days (main)'); [line(p, p.apply(lambda r: m.formula(c, r.half, day(r), D=r.D * f)[0], axis=1), f'printed days x {f}') for f in (.5, .75, 1.25, 1.5)]
    print('2) what each piece brings'); h0 = m.hedge; m.hedge = lambda *a: 0.
    line(p, p.apply(lambda r: m.formula(c, r.half, day(r))[0], axis=1), 'no hedge piece'); line(p, p.apply(lambda r: m.formula(c, r.half, day(r), mix=False)[0], axis=1), 'no hedge, no mix'); line(p, p.apply(lambda r: m.formula(c, r.half, day(r), b=m.back(r.half, 2))[0], axis=1), 'no hedge, base a year ago'); m.hedge = h0
    mix = p.form - p.B_nomix; line(p, p.S_last + mix, 'last margin + mix effect only (no gold price)'); line(p, p.O2 + mix, 'O2 + mix effect'); line(p, (p.form + p.O2) / 2, 'middle of main formula and O2')
    def o3(h, lag):                                                                      # price in the half against the price some months earlier, change of that, slope fitted
        f = lambda x: m.G.usd[m.months(x)].mean() / m.G.usd[m.months(x) - lag].mean() - 1; X, Y, i = [], [], m.back(h)
        while pd.notna(m.gm(c, m.back(i))): X.append(f(i) - f(m.back(i))); Y.append(m.gm(c, i) - m.gm(c, m.back(i))); i = m.back(i)
        X, Y = np.array(X), np.array(Y); return m.gm(c, m.back(h)) + X @ Y / (X @ X) * (f(h) - f(m.back(h)))
    print('3) the obvious idea with other fixed lags, slope fitted (O2 is lag 6)')
    for L in (3, 4, 5, 6, 8, 10): line(p, p.half.map(lambda h: o3(h, L)), f'price against {L} months earlier')
    for L in (4, 8): line(p, p.form, f'main formula against that rule with lag {L}', p.assign(**{f'x{L}': p.half.map(lambda h: o3(h, L))}).pipe(lambda q: (P.__setitem__(c, q), f'x{L}')[1])) if False else None
    print('4) random slips'); g = np.random.default_rng(1); w = [((p.form + g.normal(0, .3, len(p)) - p.actual).abs() < (p.HARD - p.actual).abs())[out].sum() for _ in range(5000)]; print(f'  0.3 points of noise on every forecast: wins 5% to 95%: {np.percentile(w, 5):.0f} to {np.percentile(w, 95):.0f} of {out.sum()}; share of runs with 70% won: {np.mean(np.array(w) >= .7 * out.sum()):.0%}')
    dd = d[out].values; b = [g.choice(dd, len(dd)).mean() for _ in range(5000)]; print(f'  redrawing halves: gain over the rival {dd.mean():.2f} points, 5% to 95%: {np.percentile(b, 5):.2f} to {np.percentile(b, 95):.2f}; share of runs with no gain {np.mean(np.array(b) <= 0):.0%}')
    e = p.form - p.actual; print('  signed error by era:', {n: round(e[k].mean(), 2) for n, k in {'before 2020': p.half < '2020', '2020-23': (p.half > '2020') & (p.half < '2024'), '2024 on': p.half > '2024'}.items()}, '; halves ending', {q: round(e[out & p.half.str.endswith(q)].mean(), 2) for q in p.half.str[5:].unique()})
