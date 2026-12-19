"""Extra checks the protocol asks of a result that meets the bars (score.py is left as first run; its output is score_first_run.txt).
1. Last days of the month left out (pool rewards to day n before month end, scaled up by days; the ratio month built the same way).
2. US Eastern months instead of UTC.  3. Noise in the pool sum.  4. Sign of misses, margins, lead."""
import sys, json, glob, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import score
out = lambda x: x[~x.month.str[:4].isin(['2020', '2021', '2022', '2023'])]
d0 = score.build(); HARD = 'S_last'


def bars(d, f='form'):
    L8 = d.dropna(subset=[f]).tail(8); o, l = score.score(out(d), f, HARD), score.score(L8, f, HARD)
    return f"outside {o['wins']}/{o['of']} (miss {o['miss']}% v {o['hard_miss']}%), last 8 {l['wins']}/{l['of']} (miss {l['miss']}%)"


b = {}
for p in glob.glob(str(H/'data/pool/page_*.json')):
    for x in json.load(open(p, encoding='utf-8')): b[x['height']] = (x['timestamp'], x['extras']['reward']/1e8)
blk = pd.DataFrame(list(b.values()), columns=['ts', 'btc']); blk['t'] = pd.to_datetime(blk.ts, unit='s', utc=True)
R = pd.read_csv(H/'reported.csv').dropna(subset=['btc_produced']).set_index('month').btc_produced
print('1. Last days of the month left out (pool sum scaled up by days):')
for n in (0, 1, 2, 3, 5, 7):
    s = {}
    for m in sorted(set(blk.t.dt.strftime('%Y-%m'))):
        per = pd.Period(m, 'M'); end = per.end_time.tz_localize('UTC')-pd.Timedelta(days=n); days = per.days_in_month
        x = blk[(blk.t >= per.start_time.tz_localize('UTC')) & (blk.t <= end)]
        s[m] = x.btc.sum()*days/(days-n)
    d = d0.copy(); d['form'] = [s.get(m, np.nan)*R[r]/s[r] if r else np.nan for m, r in zip(d0.month, d0.ratio_from)]
    print(f'   {n} days left out: {bars(d)}')
print('2. US Eastern months:', bars(score.build('rewards_btc_et')))
rng = np.random.default_rng(1); idx = {m: i for i, m in enumerate(d0.month)}
print('3. Noise in the monthly pool sum:')
for sd in (0.02, 0.05, 0.10):
    ok = []
    for _ in range(1000):
        e = 1+rng.normal(0, sd, len(d0)); d = d0.copy()
        d['form'] = [v*e[i]/e[idx[r]] if r and r in idx else np.nan for i, (v, r) in enumerate(zip(d0.form, d0.ratio_from))]
        o, l = score.score(out(d), 'form', HARD), score.score(d.dropna(subset=['form']).tail(8), 'form', HARD)
        ok.append(o['wins']/o['of'] >= .7 and l['wins'] >= 5 and o['miss'] < o['hard_miss'])
    print(f'   spread {sd:.0%}: bars met in {np.mean(ok):.0%} of draws')
pm = lambda c, x: (x[c]-x.actual).abs()/x.actual*100
o = out(d0).dropna(subset=['form']); m = (pm('S_last', o)-pm('form', o)).sort_values()
print('4. Smallest margins over S_last outside 2020-23 (points):', ', '.join(f'{q} {v:.1f}' for q, v in zip(o.month[m.index], m))[:220])
e = (d0.form-d0.actual)/d0.actual*100
print('   misses of the last 8 (%):', ', '.join(f'{q} {v:+.1f}' for q, v in zip(d0.month[-8:], e[-8:])))
print('   lead (release time minus month end, days):', o.assign(l=(pd.to_datetime(o.released)-pd.PeriodIndex(o.month, freq='M').end_time).dt.total_seconds()/86400).l.round(1).describe()[['min', '50%', 'max']].to_dict())
