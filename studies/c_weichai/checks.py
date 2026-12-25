"""Checks made after the first score. They change nothing in it.   checks.py > out_checks.txt"""
import contextlib, io, runpy, pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()): S = runpy.run_path(str(H / 'score.py'))
P = S['PA'].copy(); Y = P.half.str[:4].astype(int); out = ~Y.between(2020, 2023); L = P.index >= len(P) - 8; A = P.actual; R = 'S_kqfx'
miss = lambda f, a=A: (f / a - 1).abs() * 100
def show(n, f, r, k=out, a=A): e, b = miss(f, a), miss(r, a); print(f'{n}: won {int((e < b)[k].sum())}/{int(k.sum())}, miss {e[k].mean():.2f} v {b[k].mean():.2f}')
print('1. Margin of each counted half (rival miss less ours, points; below 0 = lost)'); print((miss(P[R]) - miss(P.form))[out].round(2).set_axis(P.half[out]).sort_values().to_string())
print('\n2. Leaving halves out'); show('all counted', P.form, P[R]); show('without 2018H2 (rule change)', P.form, P[R], out & (P.half != '2018H2')); show('without 2015H1 and 2018H2', P.form, P[R], out & ~P.half.isin(['2015H1', '2018H2'])); show('from 2020 on, all years', P.form, P[R], Y >= 2020)
print('middle (median) miss, counted halves: ours %.2f, rival %.2f' % (miss(P.form)[out].median(), miss(P[R])[out].median()))
print('\n3. Random error added to our forecast (10,000 draws): average wins of 15, share of draws with at least 11 wins and at least 5 of the last 8'); rng = np.random.default_rng(1); b = miss(P[R]).to_numpy(); o = out.to_numpy()
for sd in (.25, .5, 1, 2):
    e = np.abs(P.form.to_numpy() * (1 + rng.normal(0, sd / 100, (10000, len(P)))) / A.to_numpy() - 1) * 100; w = e < b; print(f'  {sd}%: {w[:, o].sum(1).mean():.1f}; {((w[:, o].sum(1) >= 11) & (w[:, L].sum(1) >= 5)).mean():.0%}')
print('\n4. The rival with the newest ratio in place of last year\'s (KION\'s sales a year ago x its early-quarter growth x this half\'s rate x newest ratio)'); K, D, KQ, FX = S['KH'], S['dem'], S['kq'], S['FX']
hs = S['HALVES']; r2 = pd.Series([(K(h - 1) + D(h - 1, h, S['ONE'])) * KQ(h) * FX(h) * a for h, a in zip(hs, P.ratio_used)]); show('counted', P.form, r2); show('last 8', P.form, r2, pd.Series(L)); print(f'  so KION\'s sales over the whole half were off by {miss(r2)[out].mean():.2f}% when stretched from one quarter')
print('\n5. Second table in the same papers (information about products and services) gives RMB 516m or 517m less for the first halves of 2016 and 2017'); T = {2016.: 18155.32, 2017.: 28056.76}
seg0, segy0 = S['seg'], S['SEGY']; g = S['rowA'].__globals__; g['SEGY'] = lambda h: T.get(h, segy0(h)); Q = pd.DataFrame([S['rowA'](h) for h in hs]); g['SEGY'] = segy0
show('with those two figures', Q.form, Q[R], out, Q.actual); show('last 8', Q.form, Q[R], pd.Series(L), Q.actual)
print('\n6. The first half of 2019: first print 32,751.93, as restated in August 2020 32,751.93 (page 11 of that paper): no change')
print('\n7. Ratio of the segment to KION in yuan, half by half'); r = pd.Series([segy0(2014.5) / (K(2014.5) * FX(2014.5))] + [seg0(h) / (K(h) * FX(h)) for h in hs], ['2014H2'] + list(P.half)); print(r.round(4).to_string()); print('average change from half to half: %.2f%%; without the two changes around 2018H2: %.2f%%' % (r.pct_change().abs().mean() * 100, r.pct_change().abs().drop(['2018H2', '2019H1']).mean() * 100))
print('how much the segment itself moves: %.1f%% on the half before, %.1f%% on the year (average, all halves)' % (seg0 and pd.Series([seg0(h) / seg0(h - .5) - 1 for h in hs]).abs().mean() * 100, pd.Series([seg0(h) / seg0(h - 1) - 1 for h in hs[1:]]).abs().mean() * 100))
print('share of the group, counted halves:', ', '.join(f'{x:.0%}' for x in pd.Series([seg0(h) / b for h, b in zip(hs[1:], S['PB'].actual)])[out[1:].to_numpy()]))
c = S['CNY']; k = S['K']; last = c.index.max(); y = float(c['2026-01-01':].mean()); h2 = float(c['2026-07-01':].mean()); ra = S['ratio'](2026.); H1 = segy0(2026.)
print(f'\n8. July to December 2026, before KION\'s result: KION guidance EUR 11,450m to 11,750m; rate so far to {last.date()}: year {y:.4f}, half {h2:.4f}; newest ratio {ra:.4f}')
for n, v in (('low', 11450), ('middle', 11600), ('high', 11750)): print(f'  {n}: RMB {ra * v * y - H1:,.0f}m')
print(f'  a year ago: RMB {seg0(2025.5):,.0f}m; rival (year ago x third-quarter growth x rate): RMB {seg0(2025.5) * k.revenue["2026Q3"] / k.revenue["2025Q3"] * h2 / FX(2025.5):,.0f}m; each EUR 100m moves it by RMB {ra * 100 * y:,.0f}m')
