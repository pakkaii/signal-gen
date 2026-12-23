"""Geely, Cathay, Air China, China Eastern. Forms and bars: frozen_choices.json, frozen_amendment.json. Run: score.py geely | cathay | airchina | eastern | pooled
Written before any revenue figure was opened. Needs the local volume files in data/ (see results.md)."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
co = sys.argv[1]; Q = pd.Period; nan = np.nan
if co == 'pooled':
    P = pd.concat([pd.read_csv(p).assign(co=n) for n, p in [('southern', H.parent / 'c_hk_trio/out_southern/periods.csv'), ('airchina', H / 'out_airchina/periods.csv'), ('eastern', H / 'out_eastern/periods.csv')]])
    a, b = (P.form / P.actual - 1).abs() * 100, (P.bar / P.actual - 1).abs() * 100; P['w'] = (a < b) & (P.lead > 0); P['a'], P['b'] = a, b
    for n, d in [('all three', P), *P.groupby('co')]:
        for v, k in [('outside 2020-23', d.out), ('last 8', d.last8), ('before 2020', d.quarter < '2020'), ('2024 on', d.quarter >= '2024')]: x = d[k]; print(f'{n:10} {v:16} {x.w.sum():3}/{len(x):<3} {x.a.mean():6.2f} v {x.b.mean():6.2f}')
    sys.exit()
OUT = H / f'out_{co}'; OUT.mkdir(exist_ok=True)
R = pd.read_csv(H / f'revenue_{co}.csv', parse_dates=['results_date']).set_index('quarter'); assert R.index.is_unique and R.actual.gt(0).all() and R.results_date.notna().all()
G = pd.read_csv(H / 'guidance.csv', parse_dates=['public']) if (H / 'guidance.csv').exists() else pd.DataFrame(columns=['company', 'quarter', 'value', 'public'])
def val(k, fd): return float(R.actual[k]) if k in R.index and R.results_date[k] <= fd else nan
def back(k, n=1):
    """period label n steps earlier: 2010H2 -> 2010H1, 2024Q2 -> 2024Q1; Geely's 2024Q1 -> 2023H2"""
    y, t, i = int(k[:4]), k[4], int(k[5]); m = 2 if t == 'H' else 4; j = y * m + i - 1 - n; r = f'{j // m}{t}{j % m + 1}'
    return '2023H2' if co == 'geely' and k == '2024Q1' and n == 1 else r
def year(k, n=1): return f'{int(k[:4]) - n}{k[4:]}'
def row(p, fd, form, **side):
    v = lambda k: val(k, fd); last = v(back(p)); S = dict(S_last=last, S_yearago=v(year(p)), S_growth=v(year(p)) * last / v(year(back(p))) if back(p)[4] == p[4] else nan, S_avg2y=(v(year(p)) + v(year(p, 2))) / 2)
    filled = [k for k, x in S.items() if np.isnan(x)]
    if co == 'geely': S = {k: last if np.isnan(x) else x for k, x in S.items()}      # frozen: last period stands in
    g = G[(G.company == co) & (G.quarter == p) & (G.public <= fd)]
    return dict(quarter=p, results_date=R.results_date[p], forecast_date=fd, actual=R.actual[p], form=form, **side, **S, S_guid=float(g.value.iloc[-1]) if len(g) else nan, stand_in=' '.join(filled))
rows = []
if co == 'geely':
    D = pd.read_csv(H / 'data/geely_rows.csv', dtype={'date': str}); D['m'] = pd.PeriodIndex(D.month, freq='M'); D = D.set_index('m'); D['d'] = pd.to_datetime(D.date)
    D['own'] = np.where(D.index.year >= 2025, D.total, D.total - D.lynk - D.livan); assert D[['own', 'total']].notna().all().all()
    def end(k): return Q(f'{k[:4]}-{int(k[5]) * (6 if k[4] == "H" else 3):02d}', freq='M')
    def n(k, c='own'):
        e = end(k); L = 6 if k[4] == 'H' else 3
        if k == '2009H2': return D[c][Q('2009-12', freq='M')] - D[c][Q('2010-06', freq='M')] / 1.421      # printed: up 42.1%
        if e not in D.index or (e.month > L and e - L not in D.index): return nan
        return D[c][e] - (0 if e.month == L else D[c][e - L])
    for p in [f'{y}H{h}' for y in range(2010, 2024) for h in (1, 2)] + [f'{y}Q{q}' for y in range(2024, 2027) for q in (1, 2, 3, 4)]:
        if p == '2024Q1' or p not in R.index: continue
        fd = D.d[end(p)]; b = back(p); x = n(p) / n(b); y = n(p) / n(year(p)); y1 = n(b) / n(year(b)); r1 = val(b, fd)
        rows.append(row(p, fd, r1 * x, F_yago_g=val(year(p), fd) * y * r1 / val(year(b), fd) / y1 if b[4] == p[4] else nan, F_yago=val(year(p), fd) * y, F_all=r1 * n(p, 'total') / n(b, 'total')))
    sides = ['F_yago_g', 'F_yago', 'F_all']; extra = {'half-years, outside': lambda d: d.out & (d.quarter.str[4] == 'H'), 'quarters (2024 on)': lambda d: d.quarter.str[4] == 'Q', 'outside, not 2025': lambda d: d.out & (d.quarter.str[:4] != '2025')}
else:
    if co == 'cathay':
        C = pd.read_csv(H / 'data/cathay_rows.csv', dtype={'date': str}); C['d'] = pd.to_datetime(C.date); C['k'] = [f'{h[:4]}H{1 if h[5:] == "06" else 2}' for h in C.half]; C = C.set_index('k')
        Y = pd.DataFrame({'rpk': C.rpk, 'cargo': C.cargo}); YP = pd.DataFrame({'rpk': C.rpk / (1 + C.rpk_pct / 100), 'cargo': C.cargo / (1 + C.cargo_pct / 100)}); DT = C.d
        e = pd.read_csv(H / 'data/cathay_early.csv').set_index('half')      # first half of 2012 and 2011, from the 2012 interim results
        Y.loc['2012H1'] = e.loc['2012H1', ['rpk', 'cargo']].astype(float); YP.loc['2012H1'] = e.loc['2011H1', ['rpk', 'cargo']].astype(float)
        per = [f'{y}H{h}' for y in range(2013, 2027) for h in (1, 2)]; first = 'H1'
    else:
        V = pd.read_csv(H / 'data/china_rows.csv', dtype={'date': str}); V = V[(V.company == co) & (V.region != 'Total')].copy(); assert V.ok.all(); V['d'] = pd.to_datetime(V.date)
        V['q'] = [str(m.asfreq('Q')) for m in pd.PeriodIndex(V.d, freq='M') - 1]; V['py'] = V.ytd_py.fillna(V.ytd / (1 + V.ytd_yoy / 100)); V['k'] = V.block + '_' + V.region
        V = V.sort_values('d').drop_duplicates(['q', 'k'], keep='last'); Y, YP, DT = V.pivot_table(index='q', columns='k', values='ytd'), V.pivot_table(index='q', columns='k', values='py'), V.groupby('q').d.max()
        per = [f'{y}Q{q}' for y in range(2016, 2027) for q in (1, 2, 3, 4)]; first = 'Q1'
    assert Y.notna().all().all() and YP.notna().all().all()
    step = lambda X, k: X.loc[k] if k.endswith(first) else X.loc[k] - X.loc[back(k)]
    U = pd.read_csv(H / 'yields.csv', parse_dates=['public']); U = U[U.company == co].sort_values('year')
    for p in per:
        b = back(p)
        if p not in Y.index or p not in R.index or b not in Y.index or (not b.endswith(first) and back(b) not in Y.index): continue
        fd = DT[p]; u = U[U.public <= fd].iloc[-1]
        w = {'rpk': u.pax, 'cargo': u.cargo * 100} if co == 'cathay' else {'rpk_Domestic': u.dom, 'rpk_Regional': u.reg, 'rpk_International': u.intl, 'cargo_Domestic': u.cargo, 'cargo_Regional': u.cargo, 'cargo_International': u.cargo}; assert not any(np.isnan(x) for x in w.values())
        S = lambda a: float(sum(a[k] * w[k] for k in w)); v, vy, l, ly = S(step(Y, p)), S(step(YP, p)), S(step(Y, b)), S(step(YP, b))
        rows.append(row(p, fd, val(year(p), fd) * v / vy * (val(b, fd) / l) / (val(year(b), fd) / ly), F_seq=val(b, fd) * v / l, F_yago=val(year(p), fd) * v / vy))
    sides = ['F_seq', 'F_yago']; chg = dict(airchina=['2019', '2023', '2024Q1'], eastern=['2017', '2018Q1'], cathay=[])[co]
    extra = {'2024 on': lambda d: d.quarter >= '2024', 'before 2020': lambda d: d.quarter < '2020'}
    if chg: extra['outside, no make-up change'] = lambda d: d.out & ~d.quarter.str.startswith(tuple(chg))
P = pd.DataFrame(rows); need = ['form', 'actual', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y']; assert P[need].notna().all().all(), P[P[need].isna().any(axis=1)].to_string()
T.report(P, sides, [], extra, OUT)
if P.stand_in.any(): print('last period stood in for:', P[P.stand_in != ''][['quarter', 'stand_in']].to_string(index=False))
