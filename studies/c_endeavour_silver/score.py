"""Endeavour Silver: quarterly revenue from the ounces sold in its early release and public prices. Rules: frozen_choices.json. Written before any figure was typed."""
import pathlib, sys
import numpy as np, pandas as pd, openpyxl
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
T.S.append('S_price'); OUT = H / 'out'; OUT.mkdir(exist_ok=True); nan = np.nan
rows = list(openpyxl.load_workbook(H / 'data/CMO-Historical-Data-Monthly.xlsx', read_only=True, data_only=True)['Monthly Prices'].iter_rows(values_only=True))
ja, jg = rows[4].index('Silver'), rows[4].index('Gold')
M = pd.DataFrame([(pd.Period(r[0].replace('M', '-'), 'M'), r[ja], r[jg]) for r in rows[6:] if r[0]], columns=['m', 'ag', 'au']).set_index('m').astype(float)
PX = M.groupby(M.index.asfreq('Q')).mean()[M.groupby(M.index.asfreq('Q')).size() == 3]
def table(name, dates): d = pd.read_csv(H / name, parse_dates=dates); d.index = pd.PeriodIndex(d.quarter, freq='Q'); assert d.index.is_unique; return d
# revenue.csv: quarter, revenue (US$m), results_date ... ; ounces.csv: quarter, early_date, early_ag, early_au, early_seen, ag, au (as in the results release)
R, Z = table('revenue.csv', ['results_date']), table('ounces.csv', ['early_date'])
out = []
for p in pd.period_range('2015Q1', '2026Q3', freq='Q'):
    if p not in R.index or p not in Z.index or pd.isna(R.revenue[p]): continue
    fd = Z.early_date[p]; early = Z.early_seen[p] in ('copy', 'excerpt')
    pub = lambda k: k in R.index and R.results_date[k] <= fd
    rev = lambda k: float(R.revenue[k]) if pub(k) else nan
    val = lambda ag, au, k: (ag * PX.ag[k] + au * PX.au[k]) / 1e6
    vpast = lambda k, at=None: val(Z.ag[k], Z.au[k], at or k) if k in Z.index and pub(k) else nan
    v = val(Z.early_ag[p], Z.early_au[p], p) if early else val(Z.ag[p], Z.au[p], p)
    L = [p - i for i in (1, 2, 3, 4)]; l = p - 1; ratio = rev(l) / vpast(l)
    sim = T.simple(rev, p); sim['S_price'] = ratio * vpast(l, p)
    out.append(dict(quarter=str(p), results_date=R.results_date[p], forecast_date=fd, early=early, actual=float(R.revenue[p]), form=v * ratio, F_plain=v,
                    F_avg4=v * sum(rev(k) for k in L) / sum(vpast(k) for k in L), F_add=v + rev(l) - vpast(l), **sim, S_guid=nan, ratio=float(R.revenue[p]) / v, dpx=PX.ag[p] / PX.ag[l] * 100 - 100))
A = pd.DataFrame(out); print('not in the count (sold ounces not seen in the early release, or no figure to start from):', list(A[~A.early | A.form.isna()].quarter))
P = A[A.early & A.form.notna()]; F = ['F_plain', 'F_avg4', 'F_add']; Q = lambda d: d.quarter
CH = ['2019Q4', '2025Q2', '2025Q3', '2025Q4', '2026Q1']
extra = {'2015 to 2017': lambda d: Q(d) < '2018', '2018 and 2019': lambda d: Q(d).between('2018', '2019Q4'), '2024 on': lambda d: Q(d) >= '2024', 'outside, no mine changes': lambda d: d.out & ~Q(d).isin(CH),
         'outside, no silver jump >10%': lambda d: d.out & ~(d.dpx > 10), 'outside, no move over 10%': lambda d: d.out & ~(d.dpx.abs() > 10)}
T.report(P, F, ['2015Q4', '2016Q4', '2017Q4', '2018Q4', '2019Q4', '2024Q2', '2025Q2', '2025Q3', '2026Q3'], extra, OUT)
m = lambda d, c: (d[c] / d.actual - 1).abs() * 100
a = P[~P.quarter.str[:4].astype(int).between(2020, 2023)]; o = a.dropna(subset=T.S)
g = {c: round(float(m(o, c).mean()), 2) for c in ['form'] + F + T.S}; print(f'\naverage miss, {len(o)} quarters outside 2020-23 where every simple forecast exists:', g)
hard = min(T.S, key=g.get); d = a.dropna(subset=[hard]); w = m(d, 'form') < m(d, hard); l8 = P.tail(8); w8 = m(l8, 'form') < m(l8, hard)
print(f'HARDEST there: {hard}. form wins {w.sum()}/{len(d)}, miss {m(d, "form").mean():.2f} v {m(d, hard).mean():.2f}; last 8 {w8.sum()}/8, miss {m(l8, "form").mean():.2f} v {m(l8, hard).mean():.2f}')
for n, k in {'all outside': a, 'before 2025Q2': a[a.quarter < '2025Q2'], '2025Q2 on': a[a.quarter >= '2025Q2']}.items():
    print(f'how exact, {n} ({len(k)}):', {c: [f'{(m(k, c) <= x).sum()} within {x}%' for x in (1, 2, 5)] for c in ['form', 'F_plain']})
print('right side of last quarter:', {c: int((np.sign(a[c] - a.S_last) == np.sign(a.actual - a.S_last)).sum()) for c in ['form', hard]}, 'of', len(a))
print('\nrevenue / (ounces sold x public price), and the silver price move on the quarter:'); print(A[['quarter', 'early', 'ratio', 'dpx']].round(3).to_string(index=False))
