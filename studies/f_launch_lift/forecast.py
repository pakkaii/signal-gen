"""Part B of frozen_choices.json: positive Steam reviews weighted by the age of the game (new games sell at full price), x the last four quarters' revenue per weighted review."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H.parent / 'f_steam_players'
r = pd.read_csv(D / 'reviews_monthly.csv', dtype={'appid': str}); r = r[r.kind == 'base'].copy(); r['m'] = pd.PeriodIndex(r.month, freq='M'); r['t'] = r.m.map(lambda x: x.ordinal)
A = pd.read_csv(D / 'apps.csv', dtype=str).set_index('appid'); first = r[r.up > 0].groupby('appid').t.min().to_dict()
late = {'2231380': '2019-10', '2239550': '2020-10', '2208920': '2020-11', '2369390': '2021-10', '3035570': '2023-10', '2221490': '2019-03'}      # Ubisoft games that reached Steam late, months as in events.csv
first |= {a: pd.Period(m, 'M').ordinal for a, m in late.items()}; r['age'] = r.t - r.appid.map(first)
inc = A.include_from.dropna().map(lambda s: pd.Period(s, 'M').ordinal).to_dict(); r = r[[inc.get(a, -1) <= t for a, t in zip(r.appid, r.t)]]
WT = {'form': (1, .7, .4, .2), 'no weights': (1, 1, 1, 1), 'flatter': (1, .8, .6, .4), 'steeper': (1, .5, .25, .1)}; SI = ['level', 'growth', 'year_ago', 'avg4', 'avg2y']
F = pd.read_csv(D / 'reviews_forecasts.csv'); T = {'cdprojekt': 'red_segment_sales_of_products', '11bit': 'revenue_quarter', 'paradox': 'revenue_total', 'ubisoft': 'pc_net_bookings_implied'}
out = []; log = []
for c, fig in T.items():
    f = F[(F.company == c) & (F.figure == fig)].sort_values('period_end').copy(); f['q'] = pd.PeriodIndex(f.period_end, freq='Q'); f = f.set_index('q').reindex(pd.period_range(f.q.min(), f.q.max(), freq='Q')); x = r[r.company == c]
    for n, w in WT.items():
        k = np.select([x.age < 3, x.age < 12, x.age < 36], w[:3], w[3]); s = (x.up * k).groupby(x.m.dt.asfreq('Q')).sum().reindex(f.index); f[n] = s * sum((f.y / s).shift(i) for i in range(1, 5)) / 4; f['sig_' + n] = s
    f['company'] = c; f = f[f.y.notna()]; f['out'] = ~f.index.year.isin([2020, 2021, 2022, 2023]); g = f[f[SI + ['form']].notna().all(axis=1)].copy(); g['last8'] = False; g.iloc[-8:, g.columns.get_loc('last8')] = True
    m = lambda d, k: (d[k] / d.y - 1).abs() * 100; pre = g[~g['last8']]; preo = pre[pre.out]; base = preo if len(preo) >= 8 else pre
    hard = min(SI, key=lambda k: m(base, k).mean()); g['hard'] = hard; g['bench'] = g[hard]; out.append(g); preo = g[~g['last8'] & g.out]
    log.append(f'\n{c}: {len(g)} quarters {g.index[0]} to {g.index[-1]}; hardest simple before the last 8 outside 2020-23 ({len(base)} quarters): {hard}')
    V = {'all': g, 'outside 2020-23': g[g.out], 'outside, before last 8': preo, 'last 8': g[g['last8']]}
    for v, d in V.items(): log.append(f'  {v:24}' + ' | '.join(f'{n}: {int((m(d, n) < m(d, "bench")).sum())}/{len(d)} {m(d, n).mean():.1f}' for n in WT) + f' | simple {m(d, "bench").mean():.1f} | every simple, outside view: ' * (v == 'outside 2020-23') + (', '.join(f'{k} {int((m(d, "form") < m(d, k)).sum())}/{len(d)} {m(d, k).mean():.1f}' for k in SI) if v == 'outside 2020-23' else f' | simple {m(d, "bench").mean():.1f}'))
    rr = (g.y / g['sig_form']); r0 = g.y / g['sig_no weights']; log.append(f'  typical quarterly move in revenue per review: weighted {np.log(rr).diff().abs().median():.0%}, unweighted {np.log(r0).diff().abs().median():.0%}')
P = pd.concat(out); P.index.name = 'quarter'; P[['company', 'period_end', 'y', 'out', 'last8', 'hard', 'bench'] + SI + list(WT) + ['sig_form']].to_csv(H / 'periods.csv'); print('\n'.join(log))
