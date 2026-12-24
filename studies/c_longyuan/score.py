"""China Longyuan Power: quarterly revenue from its own monthly output notices. Rules: frozen_choices.json. Run once after revenue.csv is committed."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
sys.stdout.reconfigure(encoding='utf-8')
PARTS = ['wind', 'coal', 'rest']; Q = pd.Period; EXIT = Q('2024Q4', 'Q'); SEEN = ['2026Q3']
T.S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_parts']
R = T.load(H / 'revenue.csv')                                  # quarter, wind, coal, rest, actual (their sum), results_date
V = pd.read_csv(H / 'volumes.csv'); N = V.groupby('month').notice_date.first()
Y = V.pivot_table(index='month', columns='type', values='ytd_mwh'); Y.index = pd.PeriodIndex(Y.index, freq='M').asfreq('Q')
N.index = pd.PeriodIndex(N.index, freq='M').asfreq('Q'); N = pd.to_datetime(N)


def out(q):
    """First-printed output of a quarter by part, and the date it was in print."""
    if q not in Y.index or (q.quarter > 1 and q - 1 not in Y.index): return None, pd.NaT
    return (Y.loc[q] if q.quarter == 1 else Y.loc[q] - Y.loc[q - 1]), N[q]


rows = []
for q in pd.period_range('2012Q4', '2026Q3', freq='Q'):
    vol, fd = out(q)
    if vol is None or q not in R.index: print(q, 'not scored: no notice or no revenue'); continue

    def rev(k, c): return float(R.loc[k, c]) if k in R.index and R.results_date[k] <= fd else np.nan

    def v(k, c):
        x, d = out(k); return float(x[c]) if x is not None and d <= fd else np.nan

    def grow(c, c_v, drift=True):
        """Year-ago revenue x output growth x drift, for one column of revenue and one of output."""
        if v(q, c_v) <= 0: return 0.
        if not (rev(q - 4, c) > 0 and v(q - 4, c_v) > 0): return rev(q - 1, c) / v(q - 1, c_v) * v(q, c_v)
        f = rev(q - 4, c) * v(q, c_v) / v(q - 4, c_v); four = [rev(q - 1, c), v(q - 5, c_v), v(q - 1, c_v), rev(q - 5, c)]
        return f * (four[0] * four[1] / four[2] / four[3] if drift and all(x > 0 for x in four) else 1.)
    if any(np.isnan(rev(q - i, 'actual')) for i in (1, 4, 5)): print(q, 'not scored: earlier revenue not in print'); continue
    use = PARTS if q < EXIT else ['wind', 'rest']                                                  # rivals know the coal plants are gone
    val = lambda k: sum(rev(k, c) for c in use)
    s_parts = sum(rev(q - 4, c) * (rev(q - 1, c) / rev(q - 5, c) if rev(q - 5, c) > 0 else 1.) for c in use)
    rows.append(dict(quarter=str(q), results_date=R.results_date[q], forecast_date=fd, actual=float(R.actual[q]), form=sum(grow(c, c) for c in PARTS),
                     last_ratio=sum(rev(q - 1, c) / v(q - 1, c) * v(q, c) if v(q, c) > 0 and v(q - 1, c) > 0 else 0. for c in PARTS),
                     no_drift=sum(grow(c, c, False) for c in PARTS), totals_only=grow('actual', 'total'), S_guid=np.nan, S_parts=s_parts, **T.simple(val, q)))
P = pd.DataFrame(rows); o = lambda d: ~d.quarter.str[:4].astype(int).between(2020, 2023)
X = {'outside, no 2024Q3-2025Q3': lambda d: o(d) & ~d.quarter.between('2024Q3', '2025Q3'), '2012 to 2019': lambda d: d.quarter < '2020', '2024 on': lambda d: d.quarter >= '2024'}
P, HARD = T.report(P, ['last_ratio', 'no_drift', 'totals_only'], SEEN, X, H)
C, L = P[P.out], P[P.last8]; m = {s: T.miss(C, s).mean() for s in T.S}; hard = min(m, key=m.get)
print('\nHARDEST simple forecast on all counted quarters:', hard, {k: round(x, 2) for k, x in m.items()})
for s in dict.fromkeys([hard, HARD]):
    w = lambda d: int(((T.miss(d, 'form') < T.miss(d, s)) & (d.lead > 0) & d[s].notna()).sum()); a, b = T.miss(C, 'form').mean(), T.miss(C, s).mean(); la, lb = T.miss(L, 'form').mean(), T.miss(L, s).mean()
    ok = len(C) >= 12 and w(C) / len(C) >= .7 and w(L) >= 5 and a < b and la < lb
    print(f'against {s}: {w(C)}/{len(C)} = {w(C)/len(C):.0%}, miss {a:.2f} v {b:.2f}; last 8 {w(L)}/8, {la:.2f} v {lb:.2f} ->', 'worth building' if ok else 'build with caution' if a <= .9 * b and w(C) / len(C) >= .5 else 'skip')
