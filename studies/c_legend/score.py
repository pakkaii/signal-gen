"""Legend Holdings: forecasts of half-year group revenue from Lenovo's quarters, and the score. Rules: frozen_choices.json. Written and committed before any of Legend's results papers was downloaded.
Needs lenovo.csv, revenue.csv and the ECB file in data/.   score.py > out_first.txt
Money in RMB million unless said. A half is written 2015.0 (January to June) or 2015.5 (July to December). A paper is '2015H1' (six months) or 'FY2015' (full year).
revenue.csv, one row per paper: total, lenovo (revenue from outside customers), total_prior, lenovo_prior (the year-ago column of the same paper), new_disc (1 = the paper takes out, as a discontinued operation, a business that the paper before it still included), release."""
import io, pathlib, zipfile
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; nan = np.nan
K = pd.read_csv(H / 'lenovo.csv', parse_dates=['release']).set_index('quarter'); R = pd.read_csv(H / 'revenue.csv', parse_dates=['release']).set_index('paper')
X = pd.read_csv(io.BytesIO(zipfile.ZipFile(next(H.glob('data/eurofxref-hist*.zip'))).open('eurofxref-hist.csv').read()), parse_dates=['Date']).set_index('Date').sort_index()
USDCNY = (X.CNY / X.USD).dropna()                                                           # yuan per dollar, crossed through the euro
yr = int; two = lambda h: h % 1 > 0; name = lambda h: f'{yr(h)}H{2 if two(h) else 1}'; H1 = lambda y: f'{yr(y)}H1'; FY = lambda y: f'FY{yr(y)}'
qs = lambda h: [f'{yr(h)}Q{i}' for i in ((3, 4) if two(h) else (1, 2))]; back = lambda q: f'{int(q[:4]) - 1}{q[4:]}'
def fxq(q): return float(USDCNY[USDCNY.index.to_period('Q') == pd.Period(q, 'Q')].mean())   # average of the daily rates of the quarter
def fxh(h): return float(USDCNY[(USDCNY.index.to_period('Q') >= pd.Period(qs(h)[0], 'Q')) & (USDCNY.index.to_period('Q') <= pd.Period(qs(h)[1], 'Q'))].mean())
yuan = lambda q: K.revenue_usd_m[q] * fxq(q); L = lambda h: sum(yuan(q) for q in qs(h)); D = lambda h: float(K.revenue_usd_m[qs(h)].sum())
fdate = lambda h: K.release[qs(h)[1]] + pd.Timedelta(days=1)                                # forecast date: the day after Lenovo's later release
paper = lambda h: FY(h) if two(h) else H1(h); rel = lambda h: R.release[paper(h)]
newest = lambda h: H1(h) if two(h) else FY(yr(h) - 1)                                       # Legend's newest paper on the forecast date
LP = lambda p: L(int(p[2:]) + 0.) + L(int(p[2:]) + .5) if p[:2] == 'FY' else L(int(p[:4]) + 0.)   # Lenovo in yuan over the months of a paper
ratio = lambda p: R.lenovo[p] / LP(p)
def actual(h, c='total'): return R[c][FY(h)] - R[c][H1(h)] if two(h) else R[c][H1(h)]       # first prints
def scope(y):                                                                               # for January to June y: shrink last year's first-half rest where the yearly paper has since taken a business out
    if R.new_disc[FY(y - 1)] != 1: return 1.
    return (R.total_prior[FY(y - 1)] - R.lenovo_prior[FY(y - 1)]) / (R.total[FY(y - 2)] - R.lenovo[FY(y - 2)])
def base(h):                                                                                # the same half a year ago, (Lenovo, rest), on the newest footing in print on the forecast date
    y = yr(h)
    if two(h): return R.lenovo[FY(y - 1)] - R.lenovo_prior[H1(y)], (R.total[FY(y - 1)] - R.lenovo[FY(y - 1)]) - (R.total_prior[H1(y)] - R.lenovo_prior[H1(y)])
    return R.lenovo[H1(y - 1)], (R.total[H1(y - 1)] - R.lenovo[H1(y - 1)]) * scope(y)
def last(h):                                                                                # the half just before, same idea
    y = yr(h)
    if two(h): return R.lenovo[H1(y)], R.total[H1(y)] - R.lenovo[H1(y)]
    b = base(h); return R.lenovo[FY(y - 1)] - b[0], R.total[FY(y - 1)] - R.lenovo[FY(y - 1)] - b[1]
def growth(h):                                                                              # latest yearly growth of the group known on the forecast date
    y = yr(h)
    if two(h): return R.total[H1(y)] / R.total_prior[H1(y)]
    if R.new_disc[FY(y - 1)] == 1: return R.total[FY(y - 1)] / R.total_prior[FY(y - 1)]
    return (R.total[FY(y - 1)] - R.total[H1(y - 1)]) / (R.total_prior[FY(y - 1)] - R.total_prior[H1(y - 1)])
def row(h):
    n = newest(h); a = h - 1; q = qs(h)[0]; r = ratio(n); lb, rb = base(h); ll, rl = last(h); ya = lb + rb
    assert R.release[n] <= fdate(h) < rel(h) and (K.release[qs(h) + qs(a)] < fdate(h)).all(), h
    return dict(half=name(h), lenovo_release=K.release[qs(h)[1]].date(), forecast=fdate(h).date(), results=rel(h).date(), lead=(rel(h) - fdate(h)).days, actual=actual(h), actual_lenovo=actual(h, 'lenovo'), actual_rest=actual(h) - actual(h, 'lenovo'),
        ratio_used=r, lenovo_part=r * L(h), rest_part=rb, rest_last=rl,
        form=r * L(h) + rb, F_restlast=r * L(h) + rl, F_yaratio=lb / L(a) * L(h) + rb, F_plain=L(h) + rb,
        S_yearago=ya, S_last=ll + rl, S_growth=ya * growth(h), S_fx=ya * fxh(h) / fxh(a), S_lusd=ya * D(h) / D(a), S_lcny=ya * L(h) / L(a), S_early=ya * yuan(q) / yuan(back(q)), S_ratio=L(h) * R.total[n] / LP(n))
HALVES = [2015.5 + i / 2 for i in range(22)]                                                # July-December 2015 to January-June 2026
F = ['form', 'F_restlast', 'F_yaratio', 'F_plain']; S = ['S_yearago', 'S_last', 'S_growth', 'S_fx', 'S_lusd', 'S_lcny', 'S_early', 'S_ratio']
P = pd.DataFrame([row(h) for h in HALVES]); P['excluded'] = [bool(two(h) and R.new_disc[FY(h)] == 1) for h in HALVES]
P.to_csv(H / 'periods.csv', index=False, float_format='%.8g')
print('Ratio of the Lenovo line in Legend\'s papers to Lenovo\'s own dollars turned into yuan: ' + ', '.join(f'{p} {ratio(p):.4f}' for p in R.index if p != 'FY2014' and p[:2] != 'FY' or p[:2] == 'FY' and int(p[2:]) >= 2014))
print('Taken out (discontinued) in:', [p for p in R.index if R.new_disc[p] == 1], '; excluded halves:', list(P.half[P.excluded]))
def report(P, title):
    P = P.reset_index(drop=True); Y = P.half.str[:4].astype(int); ok = ~P.excluded; out = ok & ~Y.between(2020, 2023); M = pd.DataFrame({c: (P[c] / P.actual - 1).abs() * 100 for c in F + S})
    last8 = ok & (ok[::-1].cumsum()[::-1] <= 8); hm = {s: round(float(M[s][out].mean()), 3) for s in S}; HARD = min(S, key=lambda s: M[s][out].mean())
    print(f'\n######## {title}\n{len(P)} halves, {ok.sum()} not excluded, {out.sum()} counted (outside 2020-23). Average miss of the simple forecasts on the counted halves: {hm}; hardest: {HARD}')
    views = {'counted (outside 2020-23)': out, 'last 8': last8, '2015 to 2019': out & (Y < 2020), '2024 on': ok & (Y > 2023), 'last 8 counted': out & (out[::-1].cumsum()[::-1] <= 8), '2020-23': ok & ~out, 'all not excluded': ok, 'all, excluded ones too': ok | ~ok,
             'first halves, counted': out & P.half.str.endswith('H1'), 'second halves, counted': out & P.half.str.endswith('H2')}
    def rec(f, s, k, d=1.): e = (P[f] * d / P.actual - 1).abs() * 100; return int(((e < M[s]) & (P.lead > 0) & k).sum()), int(k.sum()), e[k].mean(), M[s][k].mean()
    for s in sorted(S, key=lambda s: M[s][out].mean()):
        print(f'== against {s}\n{"":28}' + ''.join(f'{f:>24}' for f in F))
        for v, k in views.items():
            if k.any() and (s == HARD or v in ('counted (outside 2020-23)', 'last 8', '2020-23')): print(f'{v:28}' + ''.join('{:>6}/{:<3}{:6.2f} v {:5.2f}'.format(*rec(f, s, k)) for f in F))
    w, m, a, b = rec('form', HARD, out); w8, m8, a8, b8 = rec('form', HARD, last8)
    print(f'BAR: {w}/{m} = {w / m:.0%}, miss {a:.3f} v {b:.3f}; last 8 {w8}/{m8}, {a8:.3f} v {b8:.3f} ->', 'too few halves' if m < 12 else 'worth building' if w / m >= .7 and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w / m >= .5 else 'skip')
    print('average gap between the main form and each simple forecast, % of actual, counted halves:', {s: round(float(((P.form - P[s]).abs() / P.actual * 100)[out].mean()), 2) for s in S})
    print('lead days (from the day after Lenovo): shortest', P.lead[out].min(), 'median', P.lead[out].median(), 'longest', P.lead[out].max())
    print('forecast shifted by', {f'{d:+.2f}%': '{}/{} {:.2f} v {:.2f}'.format(*rec('form', HARD, out, 1 + d / 100)) for d in (-2, -1, -.5, -.25, .25, .5, 1, 2)})
    lo = [(rec('form', HARD, out & (P.index != i)), P.half[i]) for i in P.index[out]]; print('dropping one half: ratio of misses from', *[f((round(float(x[0][2] / x[0][3]), 3), x[1], x[0][:2]) for x in lo) for f in (min, max)])
    print('where the miss comes from, % of actual group revenue, average size on the counted halves: Lenovo part', round(float(((P.lenovo_part - P.actual_lenovo).abs() / P.actual * 100)[out].mean()), 3), ', rest', round(float(((P.rest_part - P.actual_rest).abs() / P.actual * 100)[out].mean()), 3))
    print('the rest on its own (total less Lenovo), counted halves: miss of "a year ago"', round(float((P.rest_part / P.actual_rest - 1).abs()[out].mean() * 100), 1), '%, of "last half"', round(float((P.rest_last / P.actual_rest - 1).abs()[out].mean() * 100), 1), '%; Lenovo line alone', round(float((P.lenovo_part / P.actual_lenovo - 1).abs()[out].mean() * 100), 3), '%; share of Lenovo in the group', round(float((P.actual_lenovo / P.actual)[out].min()), 3), 'to', round(float((P.actual_lenovo / P.actual)[out].max()), 3))
    t = P[['half', 'forecast', 'results', 'lead', 'actual', 'form', HARD, 'actual_lenovo', 'lenovo_part', 'actual_rest', 'rest_part']].copy()
    for c in ('form', HARD): t[c + ' %'] = (P[c] / P.actual - 1) * 100
    t['won'] = np.where((M.form < M[HARD]) & (P.lead > 0), 'yes', ''); t['counted'] = np.where(out, 'yes', np.where(ok, '', 'excluded')); print('\n' + t.round(2).to_string(index=False)); return M
report(P, 'FIRST PRINTS')
seen = ['2026H1']; report(P[~P.half.isin(seen)], 'WITHOUT THE HALF SEEN BEFORE THE RULES WERE FIXED (2026H1)')
