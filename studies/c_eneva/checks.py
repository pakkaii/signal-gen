"""Extra checks the protocol asks of a result that meets the bars (score.py is left as first run; its output is score_first_run.txt).
1. Last days of the quarter left out (0, 1, 3, 5, 7, 15 days), the partial sum scaled up by days, with the ratio built the same way.
2. Noise: random error added to each quarter's ONS sum (1,000 draws per size).
3. Alternatives: 2016 headline figures as first printed; gross basis instead of net; the record since 2017 only.
4. Sign of the recent misses; lead in days per quarter (first document date minus quarter end, less 1 day for ONS)."""
import sys, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import score, plants
P = score.P
out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
d0 = score.build(); HARD = 'S_avg4'


def bars(d, f='last_ratio'):
    L8 = d.dropna(subset=[f]).tail(8); o, l = score.score(out(d), f, HARD), score.score(L8, f, HARD)
    return f"outside {o['wins']}/{o['of']} (miss {o['miss']}% v {o['hard_miss']}%), last 8 {l['wins']}/{l['of']} (miss {l['miss']}%)"


print('1. Last days left out (partial sum x days in quarter / days used; the ratio quarter built the same way):')
daily = pd.read_csv(H/'plants_daily.csv', parse_dates=['day']).set_index('day')
keep = pd.DataFrame({c: [score.in_window(c, t) for t in daily.index] for c in daily.columns}, index=daily.index)
tot = (daily*keep).sum(axis=1)
for n in (0, 1, 3, 5, 7, 15):
    s = {}
    for q in sorted(set(tot.index.to_period('Q'))):
        days = tot[(tot.index.to_period('Q') == q)]
        cut = days[days.index <= q.end_time.normalize()-pd.Timedelta(days=n)]
        s[q] = cut.sum()/1000*len(days)/len(cut) if len(cut) else np.nan
    S = pd.Series(s); d = d0.copy()
    d['last_ratio'] = [S[P(q)]*d0.set_index('quarter').actual[r]/S[P(r)] if r else np.nan for q, r in zip(d0.quarter, d0.ratio_from)]
    print(f'   {n:2d} days left out: {bars(d)}')
rng = np.random.default_rng(1)
print('2. Noise in the quarterly ONS sum (each quarter scaled by 1 + e; the ratio quarter has its own draw):')
idx = {q: i for i, q in enumerate(d0.quarter)}
for sd in (0.02, 0.05, 0.10, 0.20):
    ok = []
    for _ in range(1000):
        e = 1+rng.normal(0, sd, len(d0)); d = d0.copy()
        d['last_ratio'] = [v*e[i]/e[idx[r]] if r else np.nan for i, (v, r) in enumerate(zip(d0.last_ratio, d0.ratio_from))]
        o, l = score.score(out(d), 'last_ratio', HARD), score.score(d.dropna(subset=['last_ratio']).tail(8), 'last_ratio', HARD)
        ok.append(o['wins']/o['of'] >= 0.7 and l['wins'] >= 5 and o['miss'] < o['hard_miss'])
    print(f'   spread {sd:.0%}: bars met in {np.mean(ok):.0%} of draws')
print('3. Alternatives:')
r = pd.read_csv(H/'reported.csv')
for name, change in {'2016 headlines as printed (3,357 and 3,114 GWh, unlabelled)': {'2016Q3': 3357, '2016Q4': 3114},
                     'gross basis (plant sums; 2016 has no gross, so 2017 on)': 'gross'}.items():
    rr = r.copy()
    if change == 'gross': rr = rr[rr.gross_plant_sum.notna()].assign(thermal_gwh=lambda x: x.gross_plant_sum)
    else: rr['thermal_gwh'] = [change.get(q, v) for q, v in zip(rr.quarter, rr.thermal_gwh)]
    rr.to_csv(H/'reported_alt.csv', index=False)
    orig = score.H/'reported.csv'; score_build = score.build
    import shutil; shutil.copy(orig, H/'_keep.csv'); shutil.copy(H/'reported_alt.csv', orig)
    try: print(f'   {name}: {bars(score.build())}')
    finally: shutil.copy(H/'_keep.csv', orig); (H/'_keep.csv').unlink(); (H/'reported_alt.csv').unlink()
print(f"   from 2017 only: {bars(d0[d0.quarter >= '2017Q1'])}")
m = (d0.last_ratio-d0.actual)/d0.actual*100
print('4. Misses of the last 8 quarters (%):', ', '.join(f'{q} {v:+.1f}' for q, v in zip(d0.quarter[-8:], m[-8:])))
print('   largest misses outside 2020-23:', ', '.join(f'{q} {v:+.1f}' for q, v in sorted(zip(out(d0).quarter, m[out(d0).index]), key=lambda t: -abs(t[1]) if not np.isnan(t[1]) else 0)[:5]))
lead = (pd.to_datetime(d0.published)-pd.PeriodIndex(d0.quarter, freq='Q').end_time.normalize()).dt.days-1
print('   lead in days (first document date - quarter end - 1 day for ONS):', ', '.join(f'{q} {v}' for q, v in zip(d0.quarter, lead)))
print('   ratio reported/ONS by quarter:', ', '.join(f'{q} {a/s:.3f}' for q, a, s in zip(d0.quarter, d0.actual, d0.ons)))
