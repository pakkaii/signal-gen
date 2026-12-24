"""Hydro One transmission revenue. Forms and bars: frozen_choices.json, frozen_amendment.json. Run: score.py [--restate-bases] [--drop-days N]"""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
T.S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_rate']
Q = pd.Period; BASES = '--restate-bases' in sys.argv; DROP = int(sys.argv[sys.argv.index('--drop-days') + 1]) if '--drop-days' in sys.argv else 0
OUT = H / ('out' + ('_restated' if BASES else '') + (f'_drop{DROP}' if DROP else '')); OUT.mkdir(exist_ok=True)
R = pd.read_csv(H / 'revenue.csv', parse_dates=['results_date']); R.index = pd.PeriodIndex(R.quarter, freq='Q'); assert R.index.is_unique and R.actual.gt(0).all()
A = pd.read_csv(H / 'rates.csv', parse_dates=['public']); A['eff'] = pd.PeriodIndex(A.effective, freq='M')
M = pd.read_csv(H / 'peaks.csv', comment='#'); P = pd.Series(M.peak_mw.values, index=pd.PeriodIndex(M.month, freq='M'), dtype=float)
months = lambda q: [q.asfreq('M', 'start') + i for i in range(3)]
def u(m, day):
    """C$ per MW of monthly peak, from the newest rate in force in month m and public by that day."""
    a = A[(A.eff <= m) & (A.public <= day)].sort_values(['eff', 'public']).iloc[-1]
    ssm = a.hossm if m >= Q('2016-11', 'M') else 0
    return (a.networks - a.foregone_in_networks + ssm + a.b2m + a.nrlp + a.cllp) / a.mw_months / 1e6
def peaks_seen(q):
    """Monthly peaks of the quarter being forecast, with the last DROP days left out."""
    if not DROP: return [P[m] for m in months(q)]
    d = pd.read_csv(H / f'data/demand/PUB_Demand_{q.year}.csv', skiprows=3); t = pd.to_datetime(d.Date); d = d[(t <= q.end_time.normalize() - pd.Timedelta(days=DROP))]; g = d.groupby(t.dt.to_period('M'))['Ontario Demand'].max()
    ms = months(q); have = [m for m in ms if m in g.index]; y = lambda m: P[m - 12]
    return [float(g[m]) if m in have else float(np.mean([g[k] for k in have])) * y(m) / np.mean([y(k) for k in have]) for m in ms]
U = lambda q, day, pk=None: sum(u(m, day) * x for m, x in zip(months(q), pk or [P[m] for m in months(q)]))
U1 = lambda q, day: sum(u(m, day) for m in months(q)); PQ = lambda q: sum(P[m] for m in months(q))
b3 = Q('2017Q3'); part = {k: 55 * PQ(k) / sum(PQ(b3 - i) for i in range(3)) for k in (b3 - 2, b3 - 1)}; C = {b3: sum(part.values())}
def base(k, day):
    """Revenue of a past quarter less back-dated amounts the company printed for it (or, in the extra run, with them moved to where they belong)."""
    v = R.actual[k] - (C.get(k, 0) if R.results_date[b3] <= day else 0)
    return v + (part.get(k, 0) if BASES and R.results_date[b3] <= day else 0)
def uday(k, day): return day if BASES and k in part else R.results_date[k]      # rates the base was booked at
rows = []
for q in pd.period_range('2017Q1', '2026Q3', freq='Q'):
    fd = q.end_time.normalize() + pd.Timedelta(days=3); val = lambda k: float(R.actual[k]) if k in R.index and R.results_date[k] <= fd else np.nan
    pk = peaks_seen(q); b, l, z = q - 4, q - 1, q - 5
    form = base(b, fd) * U(q, fd, pk) / U(b, uday(b, fd)); rate = base(b, fd) * U1(q, fd) / U1(b, uday(b, fd))
    run = U(q, fd, pk) * np.mean([base(k, fd) / U(k, uday(k, fd)) for k in (q - 4, q - 3, q - 2, q - 1)])
    rows.append(dict(quarter=str(q), results_date=R.results_date[q], forecast_date=fd, actual=float(R.actual[q]), form=form, F_half=rate * (form / rate) ** .5, F_run=run,
                     F_norates=val(b) * sum(pk) / PQ(b) * (val(l) / PQ(l)) / (val(z) / PQ(z)), **T.simple(val, q), S_rate=rate, S_guid=np.nan, peak_growth=(sum(pk) / PQ(b) - 1) * 100, rate_growth=(U1(q, fd) / U1(b, R.results_date[b]) - 1) * 100))
D = pd.DataFrame(rows); assert D.drop(columns='S_guid').notna().all().all()
seen = ['2025Q3', '2026Q3']; brk = ['2017Q3', '2018Q3']
extra = {'outside, no 2017Q3, 2018Q3': lambda d: d.out & ~d.quarter.isin(brk), '2017 to 2019': lambda d: d.quarter < '2020', '2024 on': lambda d: d.quarter >= '2024',
         'outside, peaks moved over 4%': lambda d: d.out & (d.peak_growth.abs() > 4), 'outside, no fourth quarters': lambda d: d.out & ~d.quarter.str.endswith('Q4')}
X, HARD = T.report(D, ['F_half', 'F_run', 'F_norates'], seen, extra, OUT)
o = X[X.out]; m = {s: round(T.miss(o, s).mean(), 2) for s in ['form', 'F_half', 'F_run', 'F_norates'] + T.S}; print('\nmiss on scored quarters outside 2020-23:', m)
l8 = X[X.last8]; print('miss on the last 8:', {s: round(T.miss(l8, s).mean(), 2) for s in m})
print('signed miss of the form, %, outside 2020-23: mean', round(((o.form / o.actual - 1) * 100).mean(), 2), '; too high in', int((o.form > o.actual).sum()), 'of', len(o))
print(X[['quarter', 'actual', 'form', 'S_rate', 'S_yearago', 'peak_growth', 'rate_growth']].round(1).to_string(index=False))
