"""China Southern, BYD, Great Wall. Forms and bars: frozen_choices.json. Run: score.py southern | byd | gwm, or score.py byd floors"""
import io, pathlib, sys, zipfile
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
co = sys.argv[1]; FL = 'floors' in sys.argv; OUT = H / (f'out_{co}' + '_floors' * FL); OUT.mkdir(exist_ok=True); Q = pd.Period
R = T.load(H / f'revenue_{co}.csv'); V = pd.read_csv(H / f"data/{'southern' if co == 'southern' else 'autos'}_rows.csv", dtype={'date': str}); V['d'] = pd.to_datetime(V.date); V['q'] = (V.d.dt.to_period('M') - 1).dt.asfreq('Q')
# No company gives a revenue target. BYD's staff share plans set a least yearly revenue growth; scored only as a check ('floors'), since a floor does not pin a quarter.
FLOOR = [(2022, 1.30, '2022-04-22'), (2023, 1.20, '2022-04-22'), (2024, 1.20, '2022-04-22'), (2025, 1.10, '2025-03-21'), (2026, 1.10, '2025-03-21')] if FL else []
def year_total(y, fd):
    k = [Q(f'{y}Q{i}') for i in range(1, 5)]; return R.loc[k, 'actual'].sum() if all(x in R.index and R.loc[x, 'results_date'] <= fd for x in k) else np.nan
assert V.d.dt.to_period('M').sub(1).apply(lambda m: m.month % 3 == 0).all()
def guide(q, fd, val):
    """Least yearly revenue less the quarters already reported, shared like the same quarters a year before."""
    f = [(m, d) for y, m, d in FLOOR if y == q.year and pd.Timestamp(d) <= fd]
    if not f: return np.nan
    done = [val(Q(f'{q.year}Q{i}')) for i in range(1, q.quarter)]; py = [val(Q(f'{q.year - 1}Q{i}')) for i in range(1, 5)]
    return (f[0][0] * year_total(q.year - 1, fd) - sum(done)) * py[q.quarter - 1] / sum(py[q.quarter - 1:])
rows = []
if co == 'southern':
    V = V[(V.region != 'Total')].copy(); V['k'] = V.block + '_' + V.region; V['py'] = V.ytd / (1 + V.ytd_yoy / 100)
    Y, YP = V.pivot_table(index='q', columns='k', values='ytd'), V.pivot_table(index='q', columns='k', values='py'); D = V.groupby('q').d.first()
    assert Y.notna().all().all() and YP.notna().all().all()
    qv = lambda X, q: X.loc[q] if q.quarter == 1 else X.loc[q] - X.loc[q - 1]
    U = pd.read_csv(H / 'yields.csv', parse_dates=['public']); assert U.notna().all().all()
    W = pd.read_excel(H.parent / 'c_china_coal/data/CMO-Historical-Data-Monthly.xlsx', sheet_name='Monthly Prices', header=None); hr = next(i for i in range(12) if 'Crude oil, Brent' in [str(x).strip() for x in W.iloc[i]])
    c = [str(x).strip() for x in W.iloc[hr]].index('Crude oil, Brent'); W = W[W[0].astype(str).str.match(r'\d{4}M\d\d')]; P = pd.Series(pd.to_numeric(W[c], errors='coerce').values, index=pd.PeriodIndex(W[0].str.replace('M', '-'), freq='M'))
    E = pd.read_csv(io.BytesIO(zipfile.ZipFile(H.parent / 'c_suzuki/data/eurofxref-hist.zip').read('eurofxref-hist.csv')), na_values='N/A'); E.index = pd.to_datetime(E.Date); X = (E.CNY / E.USD).dropna(); X = X.groupby(X.index.to_period('M')).mean()
    F = (P * X).dropna(); F = F.groupby(F.index.asfreq('Q')).agg(['mean', 'count']); F = F[F['count'] == 3]['mean']; hist = []
    for q in sorted(Y.index):
        if (q.quarter > 1 and q - 1 not in Y.index) or q - 1 not in Y.index: continue
        fd = D[q]; g = T.getter(R, fd); val = lambda k: g('actual', k); u = U[U.public <= fd].sort_values('year')
        if not len(u) or q not in R.index: continue
        u = u.iloc[-1]; w = {'rpk_Domestic': u.dom, 'rpk_Regional': u.reg, 'rpk_International': u.intl, 'cargo_Domestic': u.cargo, 'cargo_Regional': u.cargo, 'cargo_International': u.cargo}
        S = lambda a: float(sum(a[k] * w[k] for k in w)); prev = q - 1
        if prev.quarter > 1 and prev - 1 not in Y.index: continue
        v, vy, p, py = S(qv(Y, q)), S(qv(YP, q)), S(qv(Y, prev)), S(qv(YP, prev))
        form = val(q - 4) * v / vy * (val(q - 1) / p) / (val(q - 5) / py); gr = np.log((F[q] / F[q - 4]) / (F[q - 1] / F[q - 5])) if q in F.index else np.nan
        past = [(a, b) for a, b, k in hist if k < q]; b = float(np.clip(np.polyfit([a for a, _ in past], [b for _, b in past], 1)[0], 0, 1)) if len(past) >= 12 else 0.
        fuel_day = pd.Timestamp((q.asfreq('M', 'end') + 1).start_time) + pd.Timedelta(days=4)
        r = dict(quarter=str(q), results_date=R.loc[q, 'results_date'], forecast_date=fd, actual=R.loc[q, 'actual'], form=form, F_fuel=form * np.exp(b * gr), b=b, F_seq=val(q - 1) * v / p, F_yago=val(q - 4) * v / vy, **T.simple(val, q), S_guid=guide(q, fd, val))
        assert pd.notna(gr) and max(fd, fuel_day) < r['results_date'], q
        if pd.notna(form): hist.append((gr, np.log(r['actual'] / form), q))
        rows.append(r)
    sides = ['F_fuel', 'F_seq', 'F_yago']
else:
    V = V[V.company == co].sort_values('d').drop_duplicates('q', keep='last').set_index('q'); Y = V.ytd; assert Y.notna().all()
    if co == 'byd': A = pd.read_csv(H / 'auto_share_byd.csv', parse_dates=['public']); assert A.notna().all().all()
    n = lambda q: Y[q] if q.quarter == 1 else Y[q] - Y[q - 1]
    has = lambda q: q in Y.index and (q.quarter == 1 or q - 1 in Y.index)
    for q in sorted(Y.index):
        if not (has(q) and has(q - 1)) or q not in R.index: continue
        fd = V.d[q]; g = T.getter(R, fd); val = lambda k: g('actual', k); a = 1.
        if co == 'byd': s = A[A.public <= fd].sort_values('public'); a = s.auto.iloc[-1] / s.total.iloc[-1]
        x = n(q) / n(q - 1); py = n(q - 4) if has(q - 4) else np.nan; py1 = n(q - 5) if has(q - 5) else np.nan
        rows.append(dict(quarter=str(q), results_date=R.loc[q, 'results_date'], forecast_date=fd, actual=R.loc[q, 'actual'], form=val(q - 1) * (a * x + 1 - a), F_all=val(q - 1) * x, F_yago_g=val(q - 4) * n(q) / py * (val(q - 1) / n(q - 1)) / (val(q - 5) / py1), F_yago=val(q - 4) * n(q) / py, share=a, **T.simple(val, q), S_guid=guide(q, fd, val)))
    sides = (['F_all'] if co == 'byd' else []) + ['F_yago_g', 'F_yago']
P = pd.DataFrame(rows); assert P[['form', 'actual', 'S_last', 'S_yearago', 'S_growth']].notna().all().all(), P[P[['form', 'actual', 'S_last', 'S_yearago', 'S_growth']].isna().any(axis=1)]
flag = set(R[R.get('basis_change', pd.Series('', index=R.index)).fillna('').astype(str) != ''].quarter)
extra = {'outside, no rule-change quarters': lambda d: d.out & ~d.quarter.isin(flag), '2024 on': lambda d: d.quarter >= '2024', 'before 2020': lambda d: d.quarter < '2020'}
if co == 'southern': extra['fuel line switched on'] = lambda d: d.out & (d.b > 0)
T.report(P, sides, [], extra, OUT); print('rule-change quarters:', sorted(flag & set(P.quarter)))
# the frozen cap: a pass that one fewer win would fail is held at caution
if co == 'gwm' and not FL: print('CAP: one fewer win in the last 8 (5 of 8) fails the bar -> caution, close to worth building')
