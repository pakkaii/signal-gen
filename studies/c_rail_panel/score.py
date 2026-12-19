"""Scores the form fixed in frozen_choices.json: UP, CSX and NS quarterly revenue from each railroad's own weekly carloads (STB EP 724),
times last quarter's revenue per car, with a diesel fuel-surcharge term. Inputs: data/ep724_consolidated_through_2026-12-16.xlsx,
data/eia_diesel_monthly.xls, revenue.csv (revenue.py). Output: quarters.csv, scores.csv. Misses in percent of revenue."""
import pathlib, datetime as dt, numpy as np, pandas as pd, openpyxl, xlrd
H = pathlib.Path(__file__).resolve().parent
P = lambda s: pd.Period(s, 'Q')
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y', 'S_growth3', 'S_season']


def carloads():
    wb = openpyxl.load_workbook(H/'data'/'ep724_consolidated_through_2026-12-16.xlsx', read_only=True)
    it = wb['Sheet1'].iter_rows(values_only=True); hdr = next(it); out = {}
    for r in it:
        if r[0] in ('UP', 'CSX', 'NS') and r[1] == 11 and r[5] == 'Total' and str(r[3]).startswith('Weekly Carloads By 22'):
            for h, v in zip(hdr, r):
                if isinstance(h, dt.datetime) and isinstance(v, (int, float)):
                    q = pd.Period(h.date()-dt.timedelta(days=5), 'Q'); out.setdefault((r[0], q), []).append(v)
    return {k: (np.mean(v), len(v)) for k, v in out.items()}


def diesel():
    s = xlrd.open_workbook(str(H/'data'/'eia_diesel_monthly.xls')).sheet_by_name('Data 1'); D = {}
    for i in range(3, s.nrows):
        if s.cell_value(i, 1) != '':
            d = xlrd.xldate_as_datetime(s.cell_value(i, 0), 0); D[pd.Period(d, 'M')] = s.cell_value(i, 1)
    return lambda q: np.mean([D.get(pd.Period(q.start_time, 'M')+i-2, np.nan) for i in range(3)])


def build():
    C = carloads(); Dq = diesel(); R = pd.read_csv(H/'revenue.csv', parse_dates=['filed'])
    out = []
    for co in ('UP', 'CSX', 'NS'):
        r = R[R.company == co]; A = {P(q): v for q, v in zip(r.quarter, r.revenue_musd)}; F = {P(q): f for q, f in zip(r.quarter, r.filed)}
        for q in sorted(A):
            if q < P('2016Q1'): continue
            fd = F[q]-pd.Timedelta(days=1); K = {k: v for k, v in A.items() if F[k] <= fd}
            c, n = C.get((co, q), (np.nan, 0)); c1, n1 = C.get((co, q-1), (np.nan, 0))
            ok = n >= 12 and n1 >= 12 and q-1 in K
            base = c*K[q-1]/c1 if ok else np.nan
            row = dict(company=co, quarter=str(q), filed=F[q].date(), actual=A[q], weeks=n, base=base,
                       form=base*(1+0.10*((Dq(q)-2.0)/(Dq(q-1)-2.0)-1)) if ok else np.nan,
                       form_T0=base*(1+0.10*(Dq(q)/Dq(q-1)-1)) if ok else np.nan)
            g = lambda k: K[k]/K[k-4] if k in K and k-4 in K else np.nan
            row['S_last'] = K.get(q-1, np.nan); row['S_yearago'] = K.get(q-4, np.nan)
            row['S_growth'] = K[q-1]**2/K[q-2] if q-1 in K and q-2 in K else np.nan
            row['S_avg4'] = np.mean([K[q-i] for i in range(1, 5)]) if all(q-i in K for i in range(1, 5)) else np.nan
            row['S_avg2y'] = (K[q-4]+K[q-8])/2 if q-4 in K and q-8 in K else np.nan
            gs = [g(q-i) for i in range(1, 4)]
            row['S_growth3'] = K[q-4]*np.mean(gs) if q-4 in K and not any(np.isnan(gs)) else np.nan
            sh = [K[k]/np.mean([K[k-i] for i in range(4)]) for k in K if k.quarter == q.quarter and all(k-i in K for i in range(4))]
            row['S_season'] = row['S_avg4']*np.mean(sh) if sh and not np.isnan(row['S_avg4']) else np.nan
            out.append(row)
    return pd.DataFrame(out)


def pm(x, c): return (x[c]-x.actual).abs()/x.actual*100


def score(d, f, hard):
    d = d.dropna(subset=[f]); e = pm(d, f); res = {}
    for c in SIMPLE+['base']:
        k = d[c].notna(); res[c] = (int((e[k] < pm(d, c)[k]).sum()), int(k.sum()), round(pm(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(n=len(d), wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2], all=res)


if __name__ == '__main__':
    d = build(); d.to_csv(H/'quarters.csv', index=False, float_format='%.6g')
    out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    rows = []
    for co in ('UP', 'CSX', 'NS'):
        x = d[d.company == co]; pre = x[(x.quarter >= '2017Q2') & (x.quarter <= '2024Q3')].dropna(subset=['form']+SIMPLE)
        hard = min(SIMPLE, key=lambda c: pm(pre, c).mean())
        print(f'\n{co}: hardest simple forecast fixed on {len(pre)} quarters 2017Q2-2024Q3: {hard} ({pm(pre, hard).mean():.2f}%)')
        for f in ('form', 'form_T0', 'base'):
            L8 = x.dropna(subset=[f]).tail(8)
            for v, y in {'all': x, 'outside 2020-23': out(x), 'last 8': L8}.items():
                s = score(y, f, hard); rows.append(dict(company=co, form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
                print(f"  {f:8} {v:16} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%" + (f"; v base {s['all']['base']}" if f != 'base' else ''))
                if f == 'form' and v == 'outside 2020-23': print('      every simple (wins, of, miss):', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
