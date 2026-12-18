"""Extra checks the protocol asks of a result that meets the bars (score.py is left as first run; its output is score_first_run.txt).
1. Hydro's own booking treated as the hardest simple forecast (the protocol scores company guidance as a simple forecast).
2. Noise in the World Bank prices (each month scaled by 1 + e) and in the hedge price.
3. Nearby lag weights (Hydro says 1.5 to 2 months) and the hedge rule read literally versus Hydro's 2022Q2 buy-back.
4. Sign of recent misses; lead in days; quarters the pass hangs on."""
import sys, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import score
out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
d0 = score.build()


def bars(d, hard, f='form'):
    L8 = d.dropna(subset=[f]).tail(8); o, l = score.score(out(d), f, hard, score.SIMPLE+['booking']), score.score(L8, f, hard, score.SIMPLE+['booking'])
    return f"outside {o['wins']}/{o['of']} (miss {o['miss']}% v {o['hard_miss']}%), last 8 {l['wins']}/{l['of']} (miss {l['miss']}% v {l['hard_miss']}%)"


print('1. Against Hydro\'s own booking (the price at which it had already sold part of the quarter, published with the previous results):')
print('   ', bars(d0, 'booking'))
pre = out(d0.iloc[:-8]); s = score.score(pre, 'form', 'booking', score.SIMPLE+['booking'])
print(f"    before the last 8, outside 2020-23: {s['wins']}/{s['of']} (miss {s['miss']}% v {s['hard_miss']}%)")
print('    booking mix (booked share at the booked price, the rest at the form):', bars(d0.assign(form=d0.booking_mix), 'booking'))
pm = lambda c, x: (x[c]-x.actual).abs()/x.actual*100
o = out(d0).dropna(subset=['form', 'booking']); m = (pm('booking', o)-pm('form', o)).sort_values()
print('    smallest winning margins over the booking outside 2020-23 (points):', ', '.join(f'{q} {v:.2f}' for q, v in zip(o.quarter[m.index], m) if v > 0)[:200])
print('2. Noise:')
rng = np.random.default_rng(1); AL0 = score.AL.copy()
for sd in (0.005, 0.01, 0.02):
    ok = []
    for _ in range(300):
        score.AL = AL0*(1+rng.normal(0, sd, len(AL0))); d = score.build()
        a, b = score.score(out(d), 'form', 'S_growth'), score.score(d.dropna(subset=['form']).tail(8), 'form', 'S_growth')
        c, e = score.score(out(d), 'form', 'booking', score.SIMPLE+['booking']), score.score(d.dropna(subset=['form']).tail(8), 'form', 'booking', score.SIMPLE+['booking'])
        ok.append((a['wins']/a['of'] >= .7 and b['wins'] >= 5, c['wins']/c['of'] >= .7 and e['wins'] >= 5))
    ok = np.array(ok); print(f'   monthly price error {sd:.1%}: bars met v S_growth in {ok[:, 0].mean():.0%}, v the booking in {ok[:, 1].mean():.0%} of draws')
score.AL = AL0
print('3. Nearby versions:')
lag0 = score.lagged
for name, w in {'2-month lag (0.5 m-3, m-2, m-1, 0.5 m0)': {-3: .5, -2: 1, -1: 1, 0: .5}, '1-month lag (0.5 m-1, m0, m+1, 0.5 m+2; needs the 3rd month: shorter lead)': {-1: .5, 0: 1, 1: 1, 2: .5}}.items():
    def lag(q, w=w):
        m0 = pd.Period(q.start_time, 'M'); ms = {m0+k: v for k, v in w.items()}
        return sum(score.AL[m]*v for m, v in ms.items())/3 if all(m in score.AL.index for m in ms) else np.nan
    score.lagged = lag; d = score.build(); print(f'   {name}: v S_growth {bars(d, "S_growth")}; v booking {bars(d, "booking")}')
score.lagged = lag0
import tempfile, shutil
tmp = pathlib.Path(tempfile.mkdtemp()); [shutil.copy(H/f, tmp/f) for f in ('reported.csv', 'hedges.csv', 'worldbank_aluminium_monthly.csv')]
h = pd.read_csv(tmp/'hedges.csv'); h.loc[h.for_quarter == '2022Q2', 'kt_per_quarter'] = 0; h.to_csv(tmp/'hedges.csv', index=False)
score.H = tmp; print('   2022Q2 hedge set to zero (Hydro bought back that quarter\'s volumes):', bars(score.build(), 'S_growth')); score.H = H
e = (d0.form-d0.actual)/d0.actual*100
print('4. Misses of the last 8 (%):', ', '.join(f'{q} {v:+.2f}' for q, v in zip(d0.quarter[-8:], e[-8:])))
print('   since 2024, mean miss %+.2f%%' % e[d0.quarter >= '2024Q1'].mean())
lead = (pd.to_datetime(d0.published)-pd.to_datetime(d0.forecast_date)).dt.days
print('   lead from the forecast date to the results (days): median', int(lead.median()), 'range', int(lead.min()), 'to', int(lead.max()))
