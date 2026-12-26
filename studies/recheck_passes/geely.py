"""Recheck of Geely (lists/geely.md). Reads the old study's inputs, writes nothing there. Run: python geely.py > out_geely.txt"""
import pathlib
import numpy as np, pandas as pd
import dtg_common as C
O = pathlib.Path(__file__).resolve().parent.parent / 'c_hk_four'; nan = np.nan
R = pd.read_csv(O / 'revenue_geely.csv', parse_dates=['results_date']).set_index('quarter'); D = pd.read_csv(O / 'data/geely_rows.csv', dtype={'date': str}); D.index = pd.PeriodIndex(D.month, freq='M'); D['d'] = pd.to_datetime(D.date)
D['own'] = np.where(D.index.year >= 2025, D.total, D.total - D.lynk - D.livan); D['b2'] = np.where(D.index.year >= 2025, D.total, D.total - D.livan); D['b3'] = np.where(D.index.year >= 2025, D.total, D.total - D.lynk)
def back(k):
    if k == '2024Q1': return '2023H2'
    m = 2 if k[4] == 'H' else 4; j = int(k[:4]) * m + int(k[5]) - 2; return f'{j // m}{k[4]}{j % m + 1}'
def year(k, n=1): return f'{int(k[:4]) - n}{k[4:]}'
def end(k): return pd.Period(f'{k[:4]}-{int(k[5]) * (6 if k[4] == "H" else 3):02d}', freq='M')
def n(k, c='own'):
    e, L = end(k), 6 if k[4] == 'H' else 3
    if k == '2009H2': return D[c][pd.Period('2009-12', freq='M')] - D[c][pd.Period('2010-06', freq='M')] / 1.421
    return nan if e not in D.index or (e.month > L and e - L not in D.index) else D[c][e] - (0 if e.month == L else D[c][e - L])
def wd(k):
    """Chinese working days: weekdays less public holidays (general knowledge: 1 New Year, 3 Spring Festival, 1 each Qingming, Labour Day, Dragon Boat, Mid-Autumn, 3 National Day; one more for Spring Festival and Labour Day from 2025)"""
    y, e, L = int(k[:4]), end(k), 6 if k[4] == 'H' else 3; q = [(e.month - 1) // 3 + 1] if L == 3 else [(e.month - 1) // 3, (e.month - 1) // 3 + 1]; m = 1 if y >= 2025 else 0; oct_ = y in (2009, 2017, 2020, 2025)      # years when Mid-Autumn fell in October
    return int(np.busday_count((e - L + 1).start_time.date(), (e + 1).start_time.date())) - sum({1: 4 + m, 2: 3 + m, 3: 0 if oct_ else 1, 4: 4 if oct_ else 3}[i] for i in q)
rows = []
for p in [f'{y}H{h}' for y in range(2010, 2024) for h in (1, 2)] + [f'{y}Q{q}' for y in range(2024, 2027) for q in (1, 2, 3, 4)]:
    if p == '2024Q1' or p not in R.index: continue
    fd = D.d[end(p)]; b, y, z = back(p), year(p), year(back(p)); v = lambda k: float(R.actual[k]) if k in R.index and R.results_date[k] <= fd else nan; last = v(b); f = lambda x: last if np.isnan(x) else x; same = b[4] == p[4]
    def step(j):      # last known step between the same two periods j years ago, public and not touching 2008H1 (the group was rebuilt in 2008)
        a, c = year(p, j), year(b, j); return v(a) / v(c) if same and '2008H1' not in (a, c) else nan
    st = [s for s in (step(1), step(2)) if not np.isnan(s)]; w = wd(p) / wd(b); wy = wd(p) / wd(y); g = v(y) * last / v(z) if same else nan; gw = g * wd(p) * wd(z) / wd(y) / wd(b) if same else nan; Q = p[4] == 'Q'
    rows.append(dict(quarter=p, actual=float(R.actual[p]), form=last * n(p) / n(b), F_all=last * n(p, 'total') / n(b, 'total'), B2=last * n(p, 'b2') / n(b, 'b2'), B3=last * n(p, 'b3') / n(b, 'b3'), F_yago=v(y) * n(p) / n(y), F_yago_g=g * n(p) / n(y) / (n(b) / n(z)) if same else nan,
        S_last=last, S_yearago=f(v(y)), S_growth=f(g), S_avg2y=f((v(y) + v(year(p, 2))) / 2), A1=last * w, A2=last * np.mean(st) if st else last, A3=v(y) * wy if v(y) == v(y) else last * w, A4=gw if gw == gw else last * w,
        A5=(v(y) * wy + v(year(p, 2)) * wd(p) / wd(year(p, 2))) / 2 if v(y) + v(year(p, 2)) > 0 else last * w, A6=f(g) if Q else last, A7=(gw if gw == gw else last * w) if Q else last * w))
P = pd.DataFrame(rows); P['out'] = ~P.quarter.str[:4].astype(int).between(2020, 2023)
old = pd.read_csv(O / 'out_geely/periods.csv'); assert list(old.quarter) == list(P.quarter) and (old.out == P.out).all() and (old.lead > 0).all()
bad = {}
for c in ['actual', 'form', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'F_all', 'F_yago', 'F_yago_g']: assert (P[c].isna() == old[c].isna()).all(), c; bad[c] = float((P[c] / old[c] - 1).abs().max())
print('largest difference from the recorded forecasts (share):', {k: f'{x:.1e}' for k, x in bad.items()}); assert max(bad.values()) < 1e-5
d = P[P.out]; r, l = C.rec(d, 'form', 'S_last'), C.rec(d.tail(8), 'form', 'S_last'); want = (25, 30, 5.77, 12.41, 7, 7.14, 11.78); got = (r['w'], r['n'], round(r['a'], 2), round(r['b'], 2), l['w'], round(l['a'], 2), round(l['b'], 2)); print('recorded score:', want, '\nreproduced    :', got); assert got == want
lab = dict(form='main formula', F_all='B1 joint ventures not left out', B2='only Lynk & Co left in', B3='only Livan left in', F_yago='B4 year ago x growth in vehicles', S_last='last period', S_yearago='year ago', S_growth='year ago x latest growth', S_avg2y='average of one and two years ago', A1='last period x working days', A2='last period x usual step',
    A3='year ago x working days', A4='year ago x latest growth x working days', A5='one and two years ago x working days', A6="last period; quarters x last year's step", A7='the same x working days')
A = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7']
C.report(P, A, ['F_all', 'B2', 'B3', 'F_yago'], lab, extra=dict(F_yago_g='year ago x latest change per vehicle (longer)'), drops={'A6 and A7': ['A6', 'A7']})
print('\nhalf-years and quarters apart (counted periods):')
for nme, k in (('half-years to 2019', 'H'), ('quarters from April 2024', 'Q')):
    e = d[d.quarter.str[4] == k]
    for f in ('form', 'F_all'): print(f'{nme:26}{lab[f]:32}', {lab[s]: C.cell(C.rec(e, f, s)).strip() for s in ('S_last', 'S_growth', 'A2', 'A4')})

print('\nADDED AFTER THE SCORES: does it hang on how days are counted? Last period x days, counted another way')
def cal(k): e, L = end(k), 6 if k[4] == 'H' else 3; return ((e + 1).start_time - (e - L + 1).start_time).days
def wkd(k, mask): e, L = end(k), 6 if k[4] == 'H' else 3; return int(np.busday_count((e - L + 1).start_time.date(), (e + 1).start_time.date(), weekmask=mask))
for nme, fn in (('calendar days', cal), ('weekdays, holidays not removed', lambda k: wkd(k, '1111100')), ('Monday to Saturday less holidays', lambda k: wkd(k, '1111110') - wkd(k, '1111100') + wd(k)), ('weekdays less holidays (as listed)', wd)):
    P['x'] = [l * fn(q) / fn(back(q)) for l, q in zip(P.S_last, P.quarter)]; o = P[P.out].assign(i=lambda d: d.index)
    print(f'{nme:36}', ' | '.join(f'{lab[f]}: {C.cell(C.rec(o, f, "x")).strip()}, last 8 {C.cell(C.rec(o.tail(8), f, "x")).strip()} {C.grade(o, f, "x")}' for f in ('form', 'F_all')))
P['x'] = P.A1; print('working days by period:', {q: wd(q) for q in P.quarter[P.out]}); o = P[P.out]; print('periods won against last period but not against last period x working days:', [(q, round(a, 2), round(b, 2), round(c, 2)) for q, a, b, c in zip(o.quarter, C.miss(o, 'form'), C.miss(o, 'S_last'), C.miss(o, 'A1')) if a < b and a >= c])
