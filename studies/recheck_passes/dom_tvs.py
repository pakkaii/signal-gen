"""Recheck of Dom Development and TVS Motor (lists/dom_development.md, lists/tvs_motor.md). Reads the old study's inputs, writes nothing there. Run: python dom_tvs.py > out_dom_tvs.txt"""
import pathlib
import numpy as np, pandas as pd
import dtg_common as C
O = pathlib.Path(__file__).resolve().parent.parent / 'c_dom_tvs_hypoport'; nan = np.nan
def quarters(name, dates): d = pd.read_csv(O / name, parse_dates=dates); d.index = pd.PeriodIndex(d.quarter, freq='Q'); assert d.index.is_unique; return d
def getter(R, fd): return lambda k: float(R.actual[k]) if k in R.index and R.report_date[k] <= fd else nan
def simple(r, p): return dict(S_last=r(p - 1), S_yearago=r(p - 4), S_growth=r(p - 4) * r(p - 1) / r(p - 5), S_avg2y=(r(p - 4) + r(p - 8)) / 2)
def same(P, folder, sides, want):
    """the recorded run again: every forecast, then the headline"""
    old = pd.read_csv(O / folder / 'periods.csv'); assert list(old.quarter) == list(P.quarter)
    bad = {c: float((P[c].values / old[c].values - 1).__abs__().max()) for c in ['actual', 'form', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y'] + sides}; print('largest difference from the recorded forecasts (share):', {k: f'{v:.1e}' for k, v in bad.items()}); assert max(bad.values()) < 1e-5
    P['out'] = ~P.quarter.str[:4].astype(int).between(2020, 2023); assert (old.lead > 0).all() and (P.out == old.out).all(); d = P[P.out].copy(); s, w, n, a, b, w8, a8, b8 = want; r, l = C.rec(d, 'form', s), C.rec(d.tail(8), 'form', s)
    got = (s, r['w'], r['n'], round(r['a'], 2), round(r['b'], 2), l['w'], round(l['a'], 2), round(l['b'], 2)); print('recorded score:', want, '\nreproduced    :', got); assert got == want
Sl = dict(S_last='last quarter', S_yearago='year ago', S_growth='year ago x latest growth', S_avg2y='average of one and two years ago', form='main formula')

print('=' * 30, 'DOM DEVELOPMENT', '=' * 30)
R = quarters('revenue_dom.csv', ['event_date', 'report_date']); D = quarters('dom_flats.csv', ['date']); n = pd.read_csv(O / 'data/hpi_pl_new.csv').dropna(subset=['OBS_VALUE']); N = pd.Series(n.OBS_VALUE.values, index=pd.PeriodIndex(n.TIME_PERIOD.str.replace('-', ''), freq='Q'))
rows = []
for p in pd.period_range('2015Q1', '2026Q3', freq='Q'):
    fd = D.date[p]; r = getter(R, fd); h = lambda k: float(D.flats[k]) if D.date[k] <= fd else nan; L = [p - i for i in (1, 2, 3, 4)]
    f = lambda k: N[p - 6] / N[k - 6]      # flat prices of this quarter's sales against those of quarter k, six quarters before each
    s4 = sum(map(r, L)); main4 = N[p - 6] / np.mean([N[k - 6] for k in L]); base = h(p) * s4 / sum(map(h, L)); S = simple(r, p); a = lambda k: r(k) / h(k)
    stp = np.mean([r(p - 4) / r(p - 5), r(p - 8) / r(p - 9)]); stpp = np.mean([r(p - 4) / r(p - 5) * N[p - 11] / N[p - 10], r(p - 8) / r(p - 9) * N[p - 15] / N[p - 14]]) * f(p - 1)      # price growth taken out of the old steps, this quarter's put in
    share = np.mean([r(p - 4) / sum(r(p - i) for i in (4, 5, 6, 7)), r(p - 8) / sum(r(p - i) for i in (8, 9, 10, 11))])
    rows.append(dict(quarter=str(p), actual=float(R.actual[p]), form=base * main4, F_noprice=base, F_lastflat=h(p) * a(p - 1), F_yago=h(p) * a(p - 4) * a(p - 1) / a(p - 5), **S,
        B2=h(p) * a(p - 1) * f(p - 1), B4=h(p) * a(p - 4), B5=h(p) * a(p - 4) * f(p - 4), A1=S['S_last'] * f(p - 1), A2=S['S_last'] * stp, A2p=S['S_last'] * stpp, A3=S['S_yearago'] * f(p - 4),
        A4=S['S_growth'] * f(p - 4) * N[p - 11] / N[p - 7], A5=(r(p - 4) * f(p - 4) + r(p - 8) * f(p - 8)) / 2, A6=s4 / 4, A6p=s4 / 4 * main4, A7=s4 * share, A7p=s4 * share * main4))
P = pd.DataFrame(rows); same(P, 'out_dom', ['F_noprice', 'F_lastflat', 'F_yago'], ('S_yearago', 28, 31, 8.04, 31.04, 6, 10.0, 18.35))
lab = Sl | dict(F_noprice='B1 no price step', B2='last quarter per flat, with prices', F_lastflat='B3 last quarter per flat, no prices', B4='year ago x growth in flats', B5='year ago x growth in flats x prices', A1='last quarter x prices',
    A2='last quarter x usual step', A2p='last quarter x usual step x prices', A3='year ago x prices', A4='year ago x latest growth x prices', A5='one and two years ago x prices', A6='average of last four', A6p='average of last four x prices', A7='last four x usual share', A7p='last four x usual share x prices')
C.report(P, ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'A1', 'A2', 'A2p', 'A3', 'A4', 'A5', 'A6', 'A6p', 'A7', 'A7p'], ['F_noprice', 'B2', 'F_lastflat', 'B4', 'B5'], lab, extra=dict(F_yago='year ago per flat x its latest change (longer)'))

print('\nADDED AFTER THE SCORES: does it hang on the price lag? main formula (its own lag kept) and B1 against year ago x prices lagged k quarters')
P['p'] = pd.PeriodIndex(P.quarter, freq='Q')
for k in range(2, 11):
    P['x'] = [y * N[p - k] / N[p - k - 4] if p - k - 4 in N.index else y for y, p in zip(P.S_yearago, P.p)]; o = P[P.out].assign(i=lambda d: d.index); print(f'k = {k:2}  main', *(C.cell(C.rec(v, 'form', 'x')) for v in (o, o.tail(8))), C.grade(o, 'form', 'x'), '| B1', *(C.cell(C.rec(v, 'F_noprice', 'x')) for v in (o, o.tail(8))), C.grade(o, 'F_noprice', 'x'))

print('\n\n' + '=' * 30, 'TVS MOTOR', '=' * 30)
R = quarters('revenue_tvs.csv', ['event_date', 'report_date']); M = pd.read_csv(O / 'tvs_units.csv', parse_dates=['date']); M.index = pd.PeriodIndex(M.month, freq='M'); M['ev'] = M.ev.fillna(0); g = M.groupby(M.index.asfreq('Q')); U = g[['two_dom', 'ev', 'two_exp', 'three']].sum()[g.size() == 3]
e = pd.read_csv(O / 'data/ecb_inr_usd.csv').dropna(subset=['OBS_VALUE']).pivot(index='TIME_PERIOD', columns='CURRENCY', values='OBS_VALUE').dropna(); X = e.INR / e.USD; X = X.groupby(pd.PeriodIndex(X.index, freq='Q')).mean()
def W(k, fx=1.0, ev=1.8, tw=2.2, ex=1.0): u = U.loc[k]; return (u.two_dom - u.ev) + ev * u.ev + ex * u.two_exp * fx + tw * u.three
def wd(k): return int(np.busday_count(k.start_time.date(), (k + 1).start_time.date(), weekmask='1111110'))      # Monday to Saturday
rows = []
for p in pd.period_range('2015Q1', '2026Q3', freq='Q'):
    fd = M.date[p.asfreq('M', 'end')]; r = getter(R, fd); l, y, z = p - 1, p - 4, p - 5; S = simple(r, p); m = lambda k, **o: r(k) * W(p, X[p] / X[k], **o) / W(k, **o)
    fx = lambda q, k: W(k, X[q] / X[k]) / W(k) if k in U.index else 1 + (X[q] / X[k] - 1) * U.two_exp.iloc[0] / W(U.index[0])      # the count of quarter k at the rate of quarter q; before the first count, the first known export share
    days = lambda k: wd(p) / wd(k); gd = wd(p) * wd(z) / wd(y) / wd(l); gf = fx(p, l) / fx(y, z)
    step = np.mean([r(y) / r(z), r(p - 8) / r(p - 9)]); stepf = np.mean([r(y) / r(z) / fx(y, z), r(p - 8) / r(p - 9) / fx(p - 8, p - 9)]) * fx(p, l)
    rows.append(dict(quarter=str(p), actual=float(R.actual[p]), form=m(l), F_nofx=r(l) * W(p) / W(l), F_units=r(l) * W(p, ev=1, tw=1) / W(l, ev=1, tw=1), F_yago=m(y) * r(l) / r(z) / (W(l, X[l] / X[z]) / W(z)), **S,
        B2=m(l, ev=1), B3=m(l, tw=1), B4=m(l, ev=1, tw=1), B6=m(l, tw=0), B7=m(l, tw=0, ex=0), B8=m(y), A1=r(l) * fx(p, l), A2=r(l) * days(l), A3=r(l) * step, A3f=r(l) * stepf, A4f=r(y) * fx(p, y), A4d=r(y) * days(y), A4b=r(y) * fx(p, y) * days(y),
        A5f=S['S_growth'] * gf, A5d=S['S_growth'] * gd, A5b=S['S_growth'] * gf * gd, A6=(r(y) * fx(p, y) + r(p - 8) * fx(p, p - 8)) / 2))
P = pd.DataFrame(rows); same(P, 'out_tvs', ['F_units', 'F_nofx'], ('S_growth', 25, 31, 1.71, 6.43, 8, 1.35, 4.1))
lab = Sl | dict(F_nofx='B1 no currency step', B2='electric counts as 1', B3='three-wheelers count as 1', B4='all weights 1, currency kept', F_units='B5 plain units', B6='three-wheelers left out', B7='home two-wheelers only', B8='year ago x weighted growth', A1='last quarter x rupee', A2='last quarter x working days',
    A3='last quarter x usual step', A3f='last quarter x usual step x rupee', A4f='year ago x rupee', A4d='year ago x working days', A4b='year ago x rupee x working days', A5f='year ago x latest growth x rupee', A5d='year ago x latest growth x working days', A5b='year ago x latest growth x rupee x days', A6='one and two years ago x rupee')
A = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'A1', 'A2', 'A3', 'A3f', 'A4f', 'A4d', 'A4b', 'A5f', 'A5d', 'A5b', 'A6']; P = C.report(P, A, ['F_nofx', 'B2', 'B3', 'B4', 'F_units', 'B6', 'B7', 'B8'], lab, extra=dict(F_yago='year ago x latest change per vehicle (longer)'))
d = P[P.out & ~P.quarter.isin(['2019Q1', '2019Q2'])]; print('\nwithout the two quarters touched by the unconfirmed units of March 2019:', C.both(d, 'form', A), C.rec(d, 'form', C.hardest(d, 'form', A)))
