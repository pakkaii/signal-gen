"""China Shenhua, then China Coal Energy with the same code. Form and bars: frozen_choices.json. Run: score.py shenhua | chinacoal"""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
co = sys.argv[1]; Q = pd.Period; OUT = H / (f'out_{co}' + ('_no2011' if 'no2011' in sys.argv else '')); OUT.mkdir(exist_ok=True)
R = T.load(H / f'revenue_{co}.csv'); V = pd.read_csv(H / 'volumes.csv'); V = V[V.company == co]
PR = pd.read_csv(H / 'prices_used.csv'); PR = PR[PR.company == co]; PR['public'] = pd.to_datetime(PR.public)
PROD = {'shenhua': ['coal', 'power', 'pe', 'pp'], 'chinacoal': ['own', 'traded', 'pe', 'pp', 'urea', 'methanol']}[co]
# every product in units such that volume x price = RMB million
SCALE = {'shenhua': dict(coal=1, power=1, pe=1e-3, pp=1e-3), 'chinacoal': dict.fromkeys(PROD, 1e-2)}[co]
Y = V.pivot_table(index='month', columns='product', values='ytd_volume'); M = V.pivot_table(index='month', columns='product', values='month_volume'); D = V.groupby('month').date.first()
if co == 'chinacoal':
    for X in (Y, M): X['traded'] = X.coal_total - X.own
    Y['total'], M['total'] = Y.coal_total, M.coal_total
else: Y['total'], M['total'] = Y.coal, M.coal
def ytd(q):
    """Year-to-date at the end of quarter q, and the date of the announcement that prints it (the next month's one, less that month, if the first is missing)."""
    m, n = str(q.asfreq('M', 'end')), str(q.asfreq('M', 'end') + 1)
    if m in Y.index: return Y.loc[m], pd.Timestamp(D[m])
    if n in Y.index and q.quarter < 4: return Y.loc[n] - M.loc[n], pd.Timestamp(D[n])
    return None, None
# Shenhua's March and April 2011 notices print single months only. Quarters rebuilt from the months printed at the time (January, February, May: data/y2011):
Q11 = {'2011Q1': dict(coal=27.9 + 26.2 + 34.9, power=12.84 + 9.18 + 13.96), '2011Q2': dict(coal=32.1 + 32.9 + 32.8, power=13.79 + 14.20 + 14.31)}
NO2011 = 'no2011' in sys.argv                                              # the first corrected run left these quarters out
def quarter(q, footing=None):
    if co == 'shenhua' and str(q) in Q11 and not NO2011:
        s = pd.Series(Q11[str(q)]); s['total'] = s.coal; return s, pd.Timestamp({'2011Q1': '2011-04-19', '2011Q2': '2011-07-21'}[str(q)])
    a, d = ytd(q)
    if a is None: return None, None
    if q.quarter == 1: return a, d
    b, _ = ytd(q - 1) if footing is None else (footing, None)
    return (None, None) if b is None else (a - b, d)
def pair(q):
    """Volumes of q and q-1; if the first notice of q shows the earlier year-to-date moved by more than 2%, both are put on the new footing."""
    n = str(q.asfreq('M', 'start')); foot = {}; vq, d = quarter(q); vp, _ = quarter(q - 1)
    if vq is None or vp is None: return None, None, None, ''
    note = ''
    if co == 'shenhua' and str(q) == '2011Q2':                             # businesses bought in February 2011: first quarter as in the half-year total
        vp = ytd(q)[0].reindex(vq.index) - vq; note = 'first quarter = half-year less the three months'
    if q.quarter > 1 and n in Y.index and Y.loc[n].notna().any():
        new, old = Y.loc[n] - M.loc[n], ytd(q - 1)[0]; mv = (new / old - 1).abs()
        ks = [k for k in new.index if k in mv and mv[k] > .02]
        if ks:
            vq, vp = vq.copy(), vp.copy(); note = ' '.join(f'{k}{(new[k]/old[k]-1)*100:+.0f}%' for k in ks)
            for k in ks:
                vq[k] = ytd(q)[0][k] - new[k]
                vp[k] = vp[k] * new[k] / old[k]
    return vq, vp, d, note
def price(k, fd):
    x = PR[(PR['product'] == k) & (PR.public <= fd)].sort_values('year'); return x.price.iloc[-1] if len(x) else np.nan
def ratio(a, b, fd):
    ks = [k for k in PROD if k in a and pd.notna(a[k]) and pd.notna(b[k]) and pd.notna(price(k, fd))]
    if not ({'coal'} & set(ks) or {'own'} & set(ks)): return np.nan
    f = lambda v: sum(v[k] * SCALE[k] * price(k, fd) for k in ks); return f(a) / f(b)
# coal price in yuan: World Bank monthly, Australian; ECB rates
import zipfile, io
W = pd.read_excel(H / 'data/CMO-Historical-Data-Monthly.xlsx', sheet_name='Monthly Prices', header=None); hr = next(i for i in range(12) if 'Coal, Australian' in [str(x).strip() for x in W.iloc[i]])
c = [str(x).strip() for x in W.iloc[hr]].index('Coal, Australian'); W = W[W[0].astype(str).str.match(r'\d{4}M\d\d')]; P = pd.Series(pd.to_numeric(W[c], errors='coerce').values, index=pd.PeriodIndex(W[0].str.replace('M', '-'), freq='M'))
E = pd.read_csv(io.BytesIO(zipfile.ZipFile(H.parent / 'c_suzuki/data/eurofxref-hist.zip').read('eurofxref-hist.csv')), na_values='N/A'); E.index = pd.to_datetime(E.Date); CNY = (E.CNY / E.USD).dropna(); CNY = CNY.groupby(CNY.index.to_period('M')).mean()
PY = (P * CNY).dropna(); PQ = PY.groupby(PY.index.asfreq('Q')).agg(['mean', 'count']); PQ = PQ['mean'][PQ['count'] == 3]
# Shenhua's yearly revenue target less nine months gives October to December (added after the review: frozen_choices asks for guidance; the first runs left it out).
# Targets as printed in each half-year report (RMB million); 2012's leaves out businesses just bought, so it is not used. China Coal prints none we found.
TARGET = {2013: 256800, 2014: 245700, 2015: 210000, 2016: 156000, 2017: 221500, 2018: 249300, 2019: 221200, 2020: 216300, 2021: 242600, 2022: 296600, 2023: 350000, 2024: 330000, 2025: 320000} if co == 'shenhua' else {}
rows = []; hist = []
for q in pd.period_range('2010Q2', '2026Q3', freq='Q'):
    if q not in R.index: continue
    vq, vp, fd, note = pair(q)
    if vq is None: print(q, 'no volumes'); continue
    def val(k): return float(R.asof_input[k]) if k in R.index and R.results_date[k] <= fd else np.nan
    act = float(R.actual[q]); x = ratio(vq, vp, fd); form = val(q - 1) * x
    y, _ = quarter(q - 4); ya = val(q - 4) * ratio(vq, y, fd) if y is not None else np.nan
    dp = np.log(PQ[q] / PQ[q - 1]) if q in PQ.index and q - 1 in PQ.index else np.nan
    pub = [h for h in hist if h[2] <= fd]; b = 0.
    if len(pub) >= 12: b = float(np.clip(np.polyfit([h[0] for h in pub], [h[1] for h in pub], 1)[0], 0, 1))
    if pd.notna(form) and pd.notna(dp): hist.append((dp, np.log(act / form), R.results_date[q]))
    gd = TARGET[q.year] - sum(val(q - i) for i in (1, 2, 3)) if q.quarter == 4 and q.year in TARGET else np.nan
    rows.append(dict(quarter=str(q), results_date=R.results_date[q], forecast_date=fd, actual=act, form=form, with_price=form * np.exp(b * dp) if pd.notna(dp) else np.nan, tonnes_only=val(q - 1) * vq.total / vp.total,
                     yearago_x_V=ya, b=b, restated=note, S_guid=gd, **T.simple(val, q)))
P_ = pd.DataFrame(rows); e = (P_.actual / P_.yearago_x_V).shift(1); P_['yearago_x_V_err'] = P_.yearago_x_V * e
P_ = P_[P_.quarter >= '2011Q1']; print(co, '| restated volumes:', P_[P_.restated != ''][['quarter', 'restated']].values.tolist()); print('b of the coal price, by year:', P_.groupby(P_.quarter.str[:4]).b.last().round(2).to_dict())
q_ = lambda P: P.quarter; out = lambda P: ~P.quarter.str[:4].astype(int).between(2020, 2023)
X = {'outside, no 2026Q1-Q2': lambda P: out(P) & ~q_(P).isin(['2026Q1', '2026Q2']), 'outside, no 2026': lambda P: out(P) & (q_(P) < '2026'), 'outside, 2016 on': lambda P: out(P) & (q_(P) >= '2016'), 'outside, 2011-15': lambda P: q_(P) < '2016'}
T.report(P_, ['with_price', 'tonnes_only', 'yearago_x_V', 'yearago_x_V_err'], [], X, OUT)
