"""Independent review, 26 December 2026. Own code written from frozen_choices.json; score.py is not imported.
Reads raw.csv, updates.csv (typed inputs, checked here against the saved papers), data/ (local). Prints out_review.txt."""
import pathlib, re, zipfile, io
import numpy as np, pandas as pd, openpyxl
np.set_printoptions(legacy='1.25')
HERE = pathlib.Path(__file__).resolve().parent; TXT = HERE / 'data/txt'
num = lambda s: float(s.replace(',', ''))
raw = pd.read_csv(HERE / 'raw.csv', parse_dates=['released']); upd = pd.read_csv(HERE / 'updates.csv', parse_dates=['printed']).set_index('quarter')
per = pd.read_csv(HERE / 'periods.csv')

# ---------- 1 typed figures against the papers, read again with my own patterns
print('1) TYPED FIGURES READ AGAIN FROM THE PAPERS')
bad, n = [], {}
def check(what, key, typed, found, tol=0.0006):
    n[what] = n.get(what, 0) + 1
    if found is None: bad.append((what, *key, typed, 'pattern not found'))
    elif abs(found - typed) > max(tol, 0.0): bad.append((what, *key, typed, found))
for _, r in raw.iterrows():
    f = TXT / ('results_%s_%s_%s.txt' % (r.company, r.released.strftime('%Y%m%d'), r.link.split('/')[-1][:-4])); t = f.read_text(encoding='utf-8'); key = (r.company, r.period)
    g = lambda pat: (lambda m: num(m[1]) if m else None)(re.search(pat, t, re.M))
    if r.company == 'lf':
        rev = g(r'^(?:Revenue|Turnover)(?: \d)? (\d{1,3},\d{3}(?:,\d{3})?)(?=[ ,])'); check('revenue', key, r.revenue, rev and rev / 1000)
        gp = g(r'^Gross [Pp]rofit (\d{1,3}(?:,\d{3})+)'); check('gross profit', key, r.gross_profit, gp and gp / 1000)
        iv = g(r'^Inventories (\d{1,3}(?:,\d{3})+)'); check('inventories', key, r.inventories, iv and iv / 1000)
        if pd.notna(r.gold_days): check('gold stock days', key, r.gold_days, g(r'^Gold (\d{2,3}) '))
        a = re.search(r'^Gold & Platinum ([\d,]{3,6}) ([\d,]{3,6}) [\d.]+%', t, re.M); b = re.search(r'^Fixed Price Jewellery ([\d,]{3,6}) ([\d,]{3,6}) [\d.]+%', t, re.M) or re.search(r'^Gem-set ([\d,]{3,6}) ([\d,]{3,6}) [\d.]+%', t, re.M)
        if a: check('gold sales', key, r.gold_sales, num(a[1]), 1); check('gold gross profit', key, r.gold_gp, num(a[2]), 1)
        if b: check('fixed-price sales', key, r.fixed_sales, num(b[1]), 1); check('fixed-price gross profit', key, r.fixed_gp, num(b[2]), 1)
        if pd.notna(r.gold_share): check('gold share in print', key, 1, 1 if re.search(r'(?<![\d.])%s0?%%' % re.escape(f'{r.gold_share:g}'), t) or re.search(r'(?<![\d.])%.1f%%' % r.gold_share, t) else None)
    pdfday = r.released.strftime('%Y%m%d'); check('release date is the notice date', key, 1, 1 if pdfday in f.name else None)
for k, v in n.items(): print(f'  {k:34} {v:3} read, {sum(x[0] == k for x in bad)} not matching')
print('  not matching:', bad)

# ---------- 2 gold price rebuilt from the bank files
wb = openpyxl.load_workbook(HERE / 'data/CMO-Historical-Data-Monthly.xlsx', read_only=True, data_only=True)['Monthly Prices']; rows = list(wb.iter_rows(values_only=True)); col = [i for i in range(len(rows[4])) if rows[4][i] == 'Gold'][0]
usd = pd.Series({pd.Period(year=int(r[0][:4]), month=int(r[0][5:]), freq='M'): r[col] for r in rows if r[0] and re.match(r'\d{4}M\d\d', str(r[0]))}, dtype=float)['1995-01':]
fx = pd.read_csv(HERE / 'data/eurofxref-hist.zip'); fx['m'] = pd.PeriodIndex(fx.Date, freq='M'); fx = fx[['m', 'USD', 'HKD', 'CNY']].copy(); fx[['USD', 'HKD', 'CNY']] = fx[['USD', 'HKD', 'CNY']].apply(pd.to_numeric, errors='coerce'); fx = fx.groupby('m').mean()
P = {'usd': usd, 'hkd': usd * (fx.HKD / fx.USD).reindex(usd.index).fillna(7.8), 'cny': usd * (fx.CNY / fx.USD).reindex(usd.index).bfill()}
print('\n2) GOLD PRICE rebuilt from the World Bank file and ECB rates; latest', usd.index[-1], usd.iloc[-1], '; nominal months:', len(usd))

# ---------- 3 the frozen formula, my own code
six = lambda h: pd.period_range(pd.Period(h, 'M') - 5, h, freq='M'); prev = lambda h, k=1: str(pd.Period(h, 'M') - 6 * k)
D0 = {(r.company, r.period): r for r in raw.itertuples()}; is1 = {'lf': '-09', 'css': '-06'}
def flow(c, h, f):
    r = D0.get((c, h))
    if r is None: return np.nan
    if h.endswith(is1[c]): return getattr(r, f)
    q = D0.get((c, prev(h))); return getattr(r, f) - getattr(q, f) if q else np.nan
point = lambda c, h, f: getattr(D0[(c, h)], f) if (c, h) in D0 else np.nan
margin = lambda c, h: 100 * flow(c, h, 'gross_profit') / flow(c, h, 'revenue')
ok = lambda *v: next((x for x in v if pd.notna(x)), np.nan)
def K1(h, D, c):
    p = P[c]; a = min(1., 30.4 / D); out, cost = {}, p.iloc[0]
    for m, v in p.items():
        cost = cost + a * (v - cost) if m != p.index[0] else v; out[m] = cost
    return np.mean([out[m] for m in six(h)]) / p[six(h)].mean()
memo = {}
def K(h, D, w):
    for c in ('hkd', 'cny'):
        if (h, D, c) not in memo: memo[(h, D, c)] = K1(h, D, c)
    return w * memo[(h, D, 'cny')] + (1 - w) * memo[(h, D, 'hkd')]
def stockdays(c, b):
    cost = flow(c, b, 'revenue') - flow(c, b, 'gross_profit') - (ok(flow(c, b, 'bullion_rev'), 0) if c == 'css' else 0)
    return ok(point(c, b, 'gold_days'), .5 * (point(c, b, 'inventories') + point(c, prev(b), 'inventories')) / cost * 182.5)
def lastshare(day): x = raw[(raw.company == 'lf') & (raw.released <= day) & raw.gold_share.notna()].sort_values('released'); return x.gold_share.iloc[-1] / 100 if len(x) else .7
def parts(c, b, day):
    if c == 'lf':
        s = ok(flow(c, b, 'gold_sales') / flow(c, b, 'revenue'), point(c, b, 'gold_share') / 100, lastshare(day)); a = ok(flow(c, b, 'gold_gp') / flow(c, b, 'gold_sales'), point(c, b, 'gold_margin') / 100); f = ok(flow(c, b, 'fixed_gp') / flow(c, b, 'fixed_sales'), point(c, b, 'fixed_margin') / 100)
        return (s, a, f) if pd.notna(a) and pd.notna(f) else (s, margin(c, b) / 100, np.nan)
    rt, ml, A, B = flow(c, b, 'retail_rev'), flow(c, b, 'mainland_rev'), point(c, b, 'ml_gold_mix') / 100, point(c, b, 'hk_gold_mix') / 100
    mix = (A * ml + B * (rt - ml)) / rt if pd.notna(A) and pd.notna(B) else ok(A, lastshare(day)); return rt / flow(c, b, 'revenue') * mix, margin(c, b) / 100, np.nan
def newmix(h, day, b):
    y, q = prev(h, 2), (str(pd.Period(h, 'M') - 3), h)
    if any(k not in upd.index or upd.printed[k] > day for k in q): return np.nan
    G, F = [flow('lf', y, 'gold_sales') * (1 + upd.loc[list(q), 'gold'].mean(skipna=False) / 100), flow('lf', y, 'fixed_sales') * (1 + upd.loc[list(q), 'fixed'].mean(skipna=False) / 100)]
    return G / (G + F) * (1 - ok(flow('lf', b, 'licence_rev'), 0) / flow('lf', b, 'revenue'))
def hedgeshare(c, b):
    if c == 'lf': return 0.
    x = raw[(raw.company == c) & (raw.released <= D0[(c, b)].released) & raw.hedge_pct.notna()]; return x.hedge_pct.iloc[-1] / 100 if len(x) else point(c, b, 'bullion_loans') / point(c, b, 'inventories')
def day_of(c, h): return upd.printed[h] if c == 'lf' and h in upd.index else (pd.Period(h, 'M') + 1).start_time + pd.Timedelta(days=9 if c == 'lf' else 7)
def fc(c, h, D=None, mix=True, hedged=True):
    day, b = day_of(c, h), prev(h); D = D or stockdays(c, b); w = flow(c, b, 'mainland_rev') / flow(c, b, 'revenue'); s, mg, mf = parts(c, b, day); K0, K_ = K(b, D, w), K(h, D, w); k = (1 - mg) / K0
    s2 = newmix(h, day, b) if mix and c == 'lf' and pd.notna(mf) else np.nan; x = margin(c, b) - 100 * ok(s2, s) * k * (K_ - K0) + (100 * (s2 - s) * (mg - mf) if pd.notna(s2) else 0)
    if hedged and c == 'css':
        J = lambda q: sum(z * (P[u][q] - P[u][prev(q)]) / P[u][six(q)].mean() for z, u in ((w, 'cny'), (1 - w, 'hkd'))); x -= 100 * hedgeshare(c, b) * s * k * D / 182.5 * (J(h) - J(b))
    return x
def histories(c, h):
    i = prev(h)
    while pd.notna(margin(c, prev(i))): yield i; i = prev(i)
def fitted(c, h, f):
    H = list(histories(c, h)); X, Y = np.array([f(i) for i in H]), np.array([margin(c, i) - margin(c, prev(i)) for i in H]); return margin(c, prev(h)) + (X @ Y) / (X @ X) * f(h) if len(H) >= 6 else np.nan
gap = lambda h, L: usd[six(h)].mean() / usd[six(h) - L].mean() - 1
lagrule = lambda c, h, L: fitted(c, h, lambda i: gap(i, L) - gap(prev(i), L))
def table(c):
    a, b = {'lf': ('2011-03', '2026-09'), 'css': ('2010-12', '2026-06')}[c]; hs = []
    while a <= b: hs.append(a); a = str(pd.Period(a, 'M') + 6)
    T = pd.DataFrame({'half': hs}); g = lambda f: T.half.map(f)
    T['actual'] = g(lambda h: margin(c, h)); T['form'] = g(lambda h: fc(c, h)); T['last'] = g(lambda h: margin(c, prev(h))); T['yearago'] = g(lambda h: margin(c, prev(h, 2))); T['trend'] = 2 * T['last'] - T.yearago
    T['O1'] = g(lambda h: fitted(c, h, lambda i: gap(i, 6))); T['O2'] = g(lambda h: lagrule(c, h, 6)); T['avg2'] = g(lambda h: np.mean([margin(c, prev(h, i)) for i in (1, 2)])); T['avg4'] = g(lambda h: np.mean([margin(c, prev(h, i)) for i in (1, 2, 3, 4)])); T['same2'] = g(lambda h: np.mean([margin(c, prev(h, i)) for i in (2, 4)]))
    T['lead'] = [(D0[(c, h)].released - day_of(c, h)).days for h in hs]; T['out'] = ~g(lambda h: 2020 <= int(h[:4]) <= 2023); return T
def rec(T, f, r, k=None):
    k = T.out if k is None else k; a, b = (T[f] - T.actual).abs()[k], (T[r] - T.actual).abs()[k]; return f'{int((a < b).sum())}/{len(a)}  {a.mean():.2f} v {b.mean():.2f}'
def bar(T, r):
    a, b = (T.form - T.actual).abs()[T.out], (T[r] - T.actual).abs()[T.out]; w, n, l8 = (a < b).sum(), len(a), (a < b).tail(8).sum(); return 'worth building' if w >= .7 * n and l8 >= 5 and a.mean() < b.mean() else 'build with caution' if a.mean() <= .9 * b.mean() and w >= .5 * n else 'skip'
TT = {c: table(c) for c in ('lf', 'css')}
print('\n3) THE FROZEN SCORE REBUILT')
for c, T in TT.items():
    q = per[per.company == c].reset_index(drop=True); d = max((T.form - q.form).abs().max(), (T.actual - q.actual).abs().max(), (T.O2 - q.O2).abs().max(), (T.O1 - q.O1).abs().max())
    m = {r: round((T[r] - T.actual).abs()[T.out].mean(), 2) for r in ('last', 'yearago', 'trend', 'O1', 'O2', 'avg2', 'avg4', 'same2')}; l8 = T.index.isin(T.index[T.out][-8:])
    print(f'  {c}: largest gap to the testers\' forecasts, actuals and rivals {d:.4f} points. formula v O2 {rec(T, "form", "O2")}, last 8 {rec(T, "form", "O2", l8)} -> {bar(T, "O2")}\n     average miss of every simple forecast, counted halves: {m}\n     leads: shortest {T.lead.min()}, middle {T.lead.median()}')
T = TT['lf']; C = T.out; act = T.actual; L8 = T.index.isin(T.index[C][-8:]); css = TT['css']

print('\n4) RIVALS NOBODY NAMED (a). Formula against each, counted halves, last 8')
for r in ('avg2', 'avg4', 'same2', 'last', 'yearago'): print(f'  {r:9} {rec(T, "form", r)}   last 8 {rec(T, "form", r, L8)}')
NM = {'2025-03': 29.8, '2025-09': 29.8, '2026-03': 30.2, '2026-09': 29.8}   # company's "overall normal gross margin" in the last slides before each forecast; the 31.0 for the year to March 2025 was seen only as the comparative in the June 2026 slides
print('  last printed "overall normal gross margin", four halves only:', [(h, v, 'miss %.1f' % abs(v - act[T.half == h].iloc[0]), 'formula %.1f' % abs(T.form - act)[T.half == h].iloc[0]) for h, v in NM.items()])
T['HARD'] = T.O2; T['HARDco'] = T.O2.where(~T.half.isin(['2013-09', '2024-03']), T.half.map({'2013-09': margin('lf', '2012-09') - 2, '2024-03': 27.8}))
print('  with company hints as numbers (Sep 2013: "decrease by low single digit", taken as 2 points; Mar 2024 27.8):', rec(T, 'form', 'HARDco'), 'last 8', rec(T, 'form', 'HARDco', L8), '->', bar(T, 'HARDco'))
T['HARD13'] = T.O2.where(T.half != '2013-09', T.half.map({'2013-09': margin('lf', '2012-09') - 2})); print('  Sep 2013 hint only:', rec(T, 'form', 'HARD13'), 'last 8', rec(T, 'form', 'HARD13', L8), '->', bar(T, 'HARD13'))
print('  Sep 2013 forecast by the hint 19.6, actual %.1f, formula %.1f, O2 %.1f' % tuple(T.loc[T.half == '2013-09', ['actual', 'form', 'O2']].iloc[0]))

print('\n5) DO STOCK DAYS ADD ANYTHING? (b)')
def line(name, x, k=C): T['_x'] = x; print(f'  {name:62} v O2 {rec(T, "_x", "O2")} last 8 {rec(T, "_x", "O2", L8).split()[0]}   main v this {rec(T, "form", "_x")}')
flats = {}
for D in (45, 60, 90, 120, 150, 180, 210, 240, 270, 300, 365): flats[D] = T.half.map(lambda h: fc('lf', h, D=D)); line(f'flat stock age {D} days', flats[D])
line('printed days (main)', T.form)
def walkflat(h):    # flat age picked only on halves already reported; halves from 2008-09
    E = np.array([errs[i] for i in histories('lf', h) if np.isfinite(errs[i]).all()])
    return AG[int(E.mean(axis=0).argmin())] if len(E) >= 3 else 180
AG = [45, 60, 90, 120, 150, 180, 210, 240, 270, 300, 365]; errs = {i: np.array([abs(fc('lf', i, D=D, mix=False) - margin('lf', i)) for D in AG]) for i in histories('lf', '2026-09')}
if 1:
    W = T.half.map(walkflat); line('flat age picked on earlier halves only', pd.Series([fc('lf', h, D=d) for h, d in zip(T.half, W)])); print('     ages picked:', dict(zip(T.half[C], W[C])))
lags = {L: T.half.map(lambda h: lagrule('lf', h, L)) for L in range(1, 13)}
for L in (1, 2, 3, 4, 5, 6, 8, 12): line(f'fitted price rule, gold against {L} months earlier', lags[L])
def walklag(h):
    H = list(histories('lf', h)); e = {}
    for L in range(1, 13): X = np.array([gap(i, L) - gap(prev(i), L) for i in H]); Y = np.array([margin('lf', i) - margin('lf', prev(i)) for i in H]); e[L] = ((Y - X * (X @ Y) / (X @ X)) ** 2).sum()
    return min(e, key=e.get)
WL = T.half.map(walklag); line('fitted price rule, lag AND slope from earlier halves only', pd.Series([lagrule('lf', h, L) for h, L in zip(T.half, WL)])); print('     lags picked:', dict(zip(T.half[C], WL[C])))
T['_wl'] = [lagrule('lf', h, L) for h, L in zip(T.half, WL)]; print('     verdict by the frozen bar if that rule were the hardest rival:', bar(T, '_wl'), '| last 8', rec(T, 'form', '_wl', L8))
rng = np.random.default_rng(7); days = np.array([stockdays('lf', prev(h)) for h in T.half]); sh = []
grid = sorted(set(days)); lut = {(h, d): fc('lf', h, D=d) for h in T.half[C] for d in days}
for _ in range(2000):
    d = rng.permutation(days[C.values]); sh.append(np.mean([abs(lut[(h, x)] - a) for h, x, a in zip(T.half[C], d, act[C])]))
main = (T.form - act).abs()[C].mean(); print(f'  printed days shuffled among the counted halves: average miss {np.mean(sh):.2f}, 5% to 95% {np.percentile(sh, 5):.2f} to {np.percentile(sh, 95):.2f}; true order {main:.2f} beats {np.mean(np.array(sh) > main):.0%} of shuffles')
p1 = (T.half >= '2016-09') & C; print('  days in print for gold alone (Sep 2016 on):', 'main', rec(T, 'form', 'O2', p1), end='')
for D in (90, 180, 270, 365): T['_x'] = flats[D]; print(f' | flat {D}:', rec(T, '_x', 'O2', p1), end='')
p0 = (T.half < '2016-09') & C; print('\n  before that (all-stock days):          main', rec(T, 'form', 'O2', p0), end='')
for D in (90, 180, 270, 365): T['_x'] = flats[D]; print(f' | flat {D}:', rec(T, '_x', 'O2', p0), end='')
print('\n  the company\'s own "normal" gold margin (slides) against the one the stock clock implies, 1 - (1 - gold margin)/K:')
for h, nm, src in (('2024-09', 22.8, 'Nov 2024'), ('2025-09', 22.3, 'Nov 2025'), ('2026-09', 25.4, 'Nov 2026; gold and platinum 25.6')):
    w = flow('lf', h, 'mainland_rev') / flow('lf', h, 'revenue'); mg = flow('lf', h, 'gold_gp') / flow('lf', h, 'gold_sales'); D = point('lf', h, 'gold_days'); im = lambda D: 100 * (1 - (1 - mg) / K(h, D, w)); fit = min(range(10, 401, 5), key=lambda D: abs(im(D) - nm))
    print(f'    {h}: gold margin {100 * mg:.1f}, printed normal {nm}; clock with printed {D:.0f} days {im(D):.1f}; 180 days {im(180):.1f}; 90 days {im(90):.1f}; the age that matches the company {fit} days  ({src})')

print('\n6) CHOW SANG SANG (c)')
HL = {'2011-06': 62.913 + 9.853, '2011-12': 142.511, '2012-06': -3.152, '2012-12': 59.687, '2013-06': -140.591, '2013-12': -240.515, '2014-06': 50.580, '2014-12': -50.091, '2015-06': -5.737, '2015-12': -96.472, '2016-06': 248.997, '2016-12': 233.782, '2017-06': 43.920, '2017-12': 42.202, '2018-06': 2.164, '2018-12': -6.054, '2019-06': 95.256, '2019-12': 347.440, '2020-06': 171.990, '2020-12': 230.910, '2021-06': 8.657, '2021-12': -40.849, '2022-06': 120.374, '2022-12': 132.524, '2023-06': 365.666, '2023-12': 546.627, '2024-06': 459.340, '2024-12': 936.815, '2025-06': 731.405, '2025-12': 1746.239, '2026-06': 867.101}   # printed net loss on bullion loans and contracts in cost of sales, HK$ m, June = half, December = year
def hl(h): v = HL.get(h, np.nan); return v if h.endswith('-06') else v - HL.get(prev(h), np.nan)
css['L'] = css.half.map(lambda h: 100 * hl(h) / flow('css', h, 'revenue')); css['Lform'] = [100 * hedgeshare('css', prev(h)) * parts('css', prev(h), day_of('css', h))[0] * (1 - margin('css', prev(h)) / 100) / K(prev(h), stockdays('css', prev(h)), flow('css', prev(h), 'mainland_rev') / flow('css', prev(h), 'revenue')) * stockdays('css', prev(h)) / 182.5 * ((P['hkd'][h] - P['hkd'][prev(h)]) / P['hkd'][six(h)].mean()) for h in css.half]
css['ex'] = css.actual + css.L; css['nohedge'] = css.half.map(lambda h: fc('css', h, hedged=False)); css['effect'] = css.nohedge - css['last']; css['exlast'] = css.ex.shift(1); css['exform'] = css.exlast + css.effect; kk = css.out & css.exlast.notna()
print('  hedge loss booked in cost of sales, share of turnover (points): printed v assumed by the frozen formula\n   ', ' '.join(f'{h}:{a:.1f}/{b:.1f}' for h, a, b in zip(css.half, css.L, css.Lform)))
kL = css.L.notna(); print(f'  size over all halves: printed {css.L[kL].abs().mean():.2f}, assumed {css.Lform[kL].abs().mean():.2f} points; correlation {css.L[kL].corr(css.Lform[kL]):.2f}')
css['x_known'] = css.nohedge + css.L.shift(1).fillna(0); a = (css.nohedge - css.actual).abs()
print('  frozen formula', rec(css, 'form', 'O2'), '| without the hedge piece', rec(css, 'nohedge', 'O2'))
for D in (60, 90, 120, 180): css['_x'] = css.half.map(lambda h: fc('css', h, D=D, hedged=False)); print(f'  no hedge piece, flat {D} days', rec(css, '_x', 'O2'), end=';')
print(f'\n  margin before hedge results (hindsight, printed later): the clock from the margin before hedging misses by {(css.exform - css.ex).abs()[kk].mean():.2f}, "same as last half" by {(css.exlast - css.ex).abs()[kk].mean():.2f}, clock closer in {((css.exform - css.ex).abs() < (css.exlast - css.ex).abs())[kk].sum()} of {kk.sum()}')
css['perfect'] = css.exform - css.L; print('  forecast of the printed margin if the true hedge result had been known:', rec(css, 'perfect', 'O2', kk))
hl_lf = {'2024-09': 229.823, '2025-03': 492.518 - 229.823, '2025-09': 409.172, '2026-03': 839.698 - 409.172, '2026-09': -289.523}   # results on gold loans and gold contracts, note on other gains and losses, exchange gains left out
print('  Luk Fook\'s hedge result is outside gross profit. If it had been inside, its margin would have been:', {h: (round(margin('lf', h), 1), round(margin('lf', h) - 100 * v / flow('lf', h, 'revenue'), 1)) for h, v in sorted(hl_lf.items())})
print('  stock days used, middle:', {c: round(np.median([stockdays(c, prev(h)) for h in TT[c].half[TT[c].out]])) for c in TT}, '; usual half-to-half move, counted:', {c: round((TT[c].actual - TT[c]['last']).abs()[TT[c].out].mean(), 2) for c in TT})

print('\n7) INDEPENDENCE (d)')
T['dg'] = T.half.map(lambda h: 100 * gap(h, 6)); T['w'] = (T.form - act).abs() < (T.O2 - act).abs(); S = T[C]; sg = np.sign(S.dg); runs = (sg != sg.shift()).cumsum() + (S.index.to_series().diff() > 1).cumsum()
print('  gold in the half against the half before (%), W = formula won:', ' '.join(f'{h}:{g:+.0f}{"W" if w else "L"}' for h, g, w in zip(S.half, S.dg, S.w)))
R = S.groupby(runs.values).agg(first=('half', 'first'), last=('half', 'last'), n=('half', 'size'), won=('w', 'sum')); print(f'  runs of rising or falling gold: {len(R)}:', '; '.join(f'{r["first"]} to {r["last"]} {r.won}/{r.n}' for _, r in R.iterrows()))
d = ((T.O2 - act).abs() - (T.form - act).abs())[C].reset_index(drop=True); print(f'  halves with gold moving 5% or more: {(S.dg.abs() >= 5).sum()}, 10% or more: {(S.dg.abs() >= 10).sum()}; gain over O2, one-step echo {d.autocorr(1):.2f}; half of the total gain comes from {int((np.sort(d)[::-1].cumsum() < d.sum() / 2).sum() + 1)} halves')
RB = [ (T.O2 - act).abs()[S.index[runs.values == i]].values - (T.form - act).abs()[S.index[runs.values == i]].values for i in sorted(set(runs.values))]; bs = [np.concatenate([RB[j] for j in rng.integers(0, len(RB), len(RB))]).mean() for _ in range(5000)]; print(f'  redrawing whole runs: gain {d.mean():.2f}, 5% to 95% {np.percentile(bs, 5):.2f} to {np.percentile(bs, 95):.2f}; no gain in {np.mean(np.array(bs) <= 0):.0%}')
for nme, k in {'before 2016': C & (T.half < '2016'), '2016 to 2019': C & (T.half >= '2016') & (T.half < '2020'), '2024 on': C & (T.half > '2024'), 'gold rising': C & (T.dg > 0), 'gold falling': C & (T.dg <= 0), 'move of 5% or more': C & (T.dg.abs() >= 5), 'smaller move': C & (T.dg.abs() < 5)}.items(): T['_w'] = T._wl; print(f'  {nme:20} v O2 {rec(T, "form", "O2", k)}   v walk-forward lag rule {rec(T, "form", "_w", k)}   signed error {(T.form - act)[k].mean():+.2f}')

print('\n8) FRAGILITY')
g = (T.O2 - act).abs() - (T.form - act).abs(); lo = []
for i in T.index[C]:
    U = T.copy(); U.loc[i, 'out'] = False; lo.append((bar(U, 'O2'), T.half[i]))
print('  leaving out one half: verdict changes for', [x for x in lo if x[0] != 'worth building'] or 'none', '; closest wins', [(h, round(x, 2)) for h, x in zip(T.half[C], g[C]) if 0 < x < .25])
def tog(k): U = T.copy(); idx = [i for i in g[C].sort_values().index if g[i] > 0][:k]; a = (U.form - act).abs() < (U.O2 - act).abs(); a[idx] = False; return int(a[C].sum()), int(a[L8].sum())
print('  narrowest wins turned to losses, 1 to 3:', [tog(k) for k in (1, 2, 3)])
for nm_, kw in {'no mix': dict(mix=False)}.items(): T['_x'] = T.half.map(lambda h: fc('lf', h, **kw)); print(f'  {nm_}:', rec(T, '_x', 'O2'), 'last 8', rec(T, '_x', 'O2', L8))
ALL = T.half.notna(); print('  counting 2020 to 2023 as well:', rec(T, 'form', 'O2', ALL), '; last 8 of all', rec(T, 'form', 'O2', T.index >= len(T) - 8), '; without the two counted halves whose margin had been seen', rec(T, 'form', 'O2', C & ~T.half.isin(['2025-09', '2026-09'])))
SEEN = ['2012-09', '2013-03', '2013-09', '2014-03', '2014-09', '2015-03', '2015-09', '2016-03', '2017-09', '2025-09', '2026-03', '2026-09']; print('  counted halves whose margin or its direction the testers had seen:', rec(T, 'form', 'O2', C & T.half.isin(SEEN)), '; not seen at all:', rec(T, 'form', 'O2', C & ~T.half.isin(SEEN)))
big = T[(T.dg <= -5) & C]; print('  halves with gold down 5% or more:', [(h, round(d), round(f, 1), round(o, 1), round(a, 1)) for h, d, f, o, a in zip(big.half, big.dg, big.form, big.O2, big.actual)], '(half, gold %, formula, O2, actual)')
dK = [(K(h, stockdays('lf', prev(h)), 0) - K(prev(h), stockdays('lf', prev(h)), 0), h, round(f - a, 1)) for h, f, a in zip(T.half, T.form, act)]; print('  largest rises in stock cost against price (rise, half, forecast less actual):', [(round(a, 3), b, c) for a, b, c in sorted(dK, reverse=True)[:4]])

print('\n9) TODAY\'S PROVISIONAL FORECAST (f), half to March 2027')
P0 = {k: v.copy() for k, v in P.items()}; D = stockdays('lf', '2026-09'); w = flow('lf', '2026-09', 'mainland_rev') / flow('lf', '2026-09', 'revenue')
def live(ch, D=D):
    global usd
    memo.clear()
    for k in P: P[k] = pd.concat([P0[k], pd.Series([P0[k].iloc[-1] * (1 + ch)] * 4, index=pd.period_range('2026-12', periods=4, freq='M'))])
    usd = P['usd']; upd.loc['2027-03', 'printed'] = pd.Timestamp('2027-04-20'); return fc('lf', '2027-03', D=D, mix=False), K('2027-03', D, w), K('2026-09', D, w), lagrule('lf', '2027-03', 6), lagrule('lf', '2027-03', 4), gap('2027-03', 6)
for ch in (-.1, 0, .1): x = live(ch); print(f'  gold from December at {1 + ch:.0%} of November: {x[0]:.1f}  (K {x[2]:.3f} -> {x[1]:.3f}); O2 {x[3]:.1f}; 4-month rule {x[4]:.1f}; average gold against the last half {x[5]:+.1%}')
for dd in (90, 180, 270): print(f'  the same with a flat {dd} days: {live(0, dd)[0]:.1f}', end=';')
Kn = live(0)[1]; allK = [K(h, stockdays('lf', prev(h)), flow('lf', prev(h), 'mainland_rev') / flow('lf', prev(h), 'revenue')) for h in T.half]; M = [margin('lf', h) for h in sorted(k[1] for k in D0 if k[0] == 'lf') if pd.notna(margin('lf', h))]
print(f'\n  K = stock cost / price: {Kn:.3f} now; past range {min(allK):.3f} to {max(allK):.3f}, highest in {T.half[int(np.argmax(allK))]}; lowest half-year margin in the data {min(M):.1f}; lowest forecast ever made {T.form.min():.1f} (actual {act[T.form.idxmin()]:.1f}); largest fall forecast before {(T.form - T["last"]).min():.1f}, now {live(0)[0] - margin("lf", "2026-09"):.1f}')
hi = [(h, round(k, 3), round(f, 1), round(a, 1)) for h, k, f, a in zip(T.half, allK, T.form, act) if k > 1.0]; print('  halves with stock dearer than the price (half, K, forecast, actual):', hi)
nm = 1 - (1 - flow('lf', '2026-09', 'gold_gp') / flow('lf', '2026-09', 'gold_sales')) ; gs = flow('lf', '2026-09', 'gold_sales') / flow('lf', '2026-09', 'revenue')
print(f'  group normal margin for the last half worked out from the slides: {margin("lf", "2026-09") + 100 * gs * (.256 - nm):.1f} (24.3 plus gold share {gs:.2f} x (25.6 - {100 * nm:.1f}))')
