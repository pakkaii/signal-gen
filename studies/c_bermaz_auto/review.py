"""Independent review of c_bermaz_auto, 26 December 2026. Written from frozen_choices.json without using score.py, make_signal.py or make_revenue.py.
Counts the raw register again, reads revenue again from the reports on disk (by a second route: year to date less year to date), rescores, and tries harder rivals.
Prints percentages and counts only: no company revenue figure goes into out_review.txt."""
import pathlib, re, subprocess, numpy as np, pandas as pd
from scipy.optimize import minimize
H = pathlib.Path(__file__).resolve().parent; D = H.parent / 'c_tan_chong_motor/data'
QS = [str(p) for p in pd.period_range('2015-01', '2026-10', freq='3M')]; back = lambda q, k: str(pd.Period(q, 'M') - 3 * k); say = print
# ---------- 1. register
OFF = set('2 3 5 6 8 Biante BT-50 CX-3 CX-30 CX-5 CX-60 CX-7 CX-8 CX-80 CX-9 MX-5 MX-30 RX-8'.split())
def load(y):
    f = D / f'cars_{y}.csv'; d = pd.read_csv(f, usecols=['date_reg', 'maker', 'model'], dtype=str) if f.exists() else pd.read_parquet(D / f'cars_{y}.parquet', columns=['date_reg', 'maker', 'model'])
    return pd.DataFrame({'t': pd.to_datetime(d.date_reg), 'maker': d.maker.astype(str), 'model': d.model.astype(str)})
C = pd.concat([load(y) for y in range(2011, 2027)], ignore_index=True); C['m'] = C.t.dt.to_period('M')
MM = C.groupby('m').size(); ours = C[C.maker.isin(['Mazda', 'Kia', 'Peugeot', 'Xpeng'])]
def brand(mk, a='2011-01-01', b='2026-12-31', off=True):
    x = ours[(ours.maker == mk) & (ours.t >= a) & (ours.t <= b)]; x = x[x.model.isin(OFF)] if mk == 'Mazda' and off else x; return x.groupby('m').size()
def q3(s, q): p = pd.Period(q, 'M'); return float(sum(s.get(p - i, 0) for i in range(3)))
ALLQ = [str(p) for p in pd.period_range('2011-04', '2026-10', freq='3M')]
def series(parts): return pd.Series({q: sum(q3(p, q) for p in parts) for q in ALLQ})
MZ = brand('Mazda'); KI = brand('Kia', '2021-04-01', '2025-11-28'); PE = brand('Peugeot', '2021-02-01', '2023-11-30'); XP = brand('Xpeng', '2024-03-14', '2026-11-16')
U = series([MZ, KI, PE, XP]); T = series([MM]); reg = pd.read_csv(H / 'registrations.csv', index_col='quarter')
say('1. REGISTER counted again'); say('  quarters where our cars differ from registrations.csv:', int((U != reg.U.reindex(U.index)).sum()), '; whole market:', int((T != reg['T'].reindex(T.index)).sum()), 'of', len(U))
say('  exact double rows are kept (one row is one car); Deepal rows:', int((C.maker.str.lower() == 'deepal').sum()), '; official Mazda filter drops', int((~ours[ours.maker == 'Mazda'].model.isin(OFF)).sum()))
say('  Peugeots December 2023 to February 2024 (left out by the rule):', int(brand('Peugeot', '2023-12-01', '2024-02-29').sum()), '; Kias after 28 November 2025:', int(brand('Kia', '2025-11-29').sum()))
# ---------- 2. revenue
def txt(f): return subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(f), '-'], capture_output=True).stdout.decode('utf8', 'replace')
num = lambda s: [int(x.replace(',', '')) for x in re.findall(r'\d{1,3}(?:,\d{3})+', s)]
YTD, YAGO, DATE, CUR = {}, {}, {}, {}
for f in (H / 'data/reports').glob('*.pdf'):
    if 'Amended' in f.stem: continue
    m = re.search(r'Qtr(\d)_(\d{4})', f.stem); k, fy = (int(m[1]), int(m[2])) if m else (3, 2014)
    q = back(f'{fy}-04', 4 - k); s = txt(f); L = s.splitlines(); i = next(i for i, l in enumerate(L) if 'GROUP REVENUE' in l); v = num(L[i])
    dt = pd.Timestamp(re.search(r'\d{1,2}\s+(?:March|June|September|December)\s+20\d\d', s)[0]); DATE[q] = dt
    YTD[q] = v[0] if len(v) == 2 else v[2]
    if k == 1: CUR[q], YAGO[q] = v
    elif len(v) == 4: CUR[q], YAGO[q] = v[:2]
    else: w = [num(l) for l in L[i - 8:i] if len(num(l)) == 2][-1]; CUR[q], YAGO[q] = w
R = {}
for q in [str(p) for p in pd.period_range('2013-01', '2026-10', freq='3M')]:
    first = q.endswith('-07')
    if q in YTD and first: R[q] = YTD[q]
    elif q in YTD and back(q, 1) in YTD: R[q] = YTD[q] - YTD[back(q, 1)]
    elif q in CUR: R[q] = CUR[q]
    else: R[q] = YAGO[back(q, -4)]
R = pd.Series(R, dtype=float); own = pd.read_csv(H / 'revenue.csv', index_col='quarter')
say('\n2. REVENUE read again from', len(YTD), 'reports'); say('  quarters differing from revenue.csv:', [q for q in R.index if R[q] != own.actual[q]])
say('  print dates differing:', [q for q in DATE if str(DATE[q].date()) != own.print_date[q]])
dif = {q: round((YAGO[back(q, -4)] / CUR[q] - 1) * 100, 2) for q in CUR if back(q, -4) in YAGO and YAGO[back(q, -4)] != CUR[q]}
say('  figures reprinted differently a year later:', dif, 'of', sum(back(q, -4) in YAGO for q in CUR))
fy = R['2016-07'] + R['2016-10'] + R['2017-01'] + R['2017-04']; L = txt(H / 'data/reports/BAuto_Qtr4_2018.pdf').splitlines(); tot = num(next(l for l in L if 'GROUP REVENUE' in l))[1]; say(f'  the year with three missing reports: our four quarters against the yearly total printed a year later: {(fy / tot - 1) * 100:+.3f}%')
# ---------- 3. score
when = lambda q: pd.Timestamp(own.print_date[q]); fd = lambda q: pd.Period(q, 'M').end_time.normalize() + pd.Timedelta(days=11)
for q in QS: assert all(when(back(q, k)) <= fd(q) for k in range(1, 7)) and when(q) > fd(q)
r = lambda q, k: R[back(q, k)]; has = lambda q, k: back(q, k) in R.index and when(back(q, k)) <= fd(q)
def main(q, u=U, sh=.75, RR=None):
    g = lambda k: (RR if RR is not None else R)[back(q, k)]; return sh * u[q] * sum(g(k) for k in range(1, 5)) / sum(u[back(q, k)] for k in range(1, 5)) + (1 - sh) * g(1)
cnt = [q for q in QS if not '2020' <= q[:4] <= '2023']; l8 = QS[-8:]; old = [q for q in cnt if q < '2020']; new = [q for q in cnt if q > '2024']
mis = lambda f, q: abs(f(q) / R[q] - 1) * 100; avg = lambda f, Q: np.mean([mis(f, q) for q in Q]); won = lambda f, g, Q: sum(mis(f, q) < mis(g, q) for q in Q)
def word(f, g, Q=cnt, flip=0):
    w, n, a, b, e = won(f, g, Q) - flip, len(Q), avg(f, Q), avg(g, Q), won(f, g, l8); return 'too few' if n < 12 else 'worth building' if w / n >= .7 and e >= 5 and a < b else 'caution' if w / n >= .5 and a <= .9 * b else 'skip'
last = lambda q: r(q, 1); t = lambda q, k: T[q] / T[back(q, k)]
def line(nm, g, f=main): say(f'  {nm:62}{avg(g, cnt):7.2f}{avg(g, l8):7.2f}   {won(f, g, cnt)}/{len(cnt)}  {won(f, g, l8)}/8  {word(f, g)}')
say('\n3. SCORE against last quarter: won, our miss, its miss')
for nm, Q in (('counted', cnt), ('last 8', l8), ('2015 to 2019', old), ('2024 to 2026', new), ('2020 to 2023', [q for q in QS if q not in cnt])): say(f'  {nm:16}{won(main, last, Q)}/{len(Q)}  {avg(main, Q):.2f}  {avg(last, Q):.2f}')
say('  verdict word:', word(main, last))
# ---------- 4. rivals
grow = lambda q: r(q, 4) * r(q, 1) / r(q, 5); mean = lambda q, n: np.mean([r(q, k) for k in range(1, n + 1)]); ml = lambda q: r(q, 1) * t(q, 1); my = lambda q: r(q, 4) * t(q, 4)
def step(q):      # usual step into this season, average of every earlier year in print, in logs
    x = [np.log(R[back(q, 4 * j)] / R[back(q, 4 * j + 1)]) for j in range(1, 13) if back(q, 4 * j + 1) in R.index]; return np.exp(np.mean(x))
def tstep(q):     # the market's own usual step into this season
    return np.exp(np.mean([np.log(T[back(q, 4 * j)] / T[back(q, 4 * j + 1)]) for j in range(1, 13) if back(q, 4 * j + 1) in T.index]))
HOL = {'2018-07', '2018-10', '2019-01', '2022-07', '2022-10', '2023-01', '2023-04', '2023-07'}      # quarters touched by a tax holiday or the one after it
GEN = {'last quarter': last, 'last x market growth': ml, 'last x growth, market by its power 0.25': lambda q: last(q) * t(q, 1) ** .25, 'power 0.5': lambda q: last(q) * t(q, 1) ** .5, 'power 0.75': lambda q: last(q) * t(q, 1) ** .75,
 'last x usual season, every year in print': lambda q: last(q) * step(q), 'the same, half strength': lambda q: last(q) * step(q) ** .5,
 'last x market growth less the market\'s usual season': lambda q: last(q) * t(q, 1) / tstep(q), 'last x market growth x own season less market season': lambda q: last(q) * t(q, 1) / tstep(q) * step(q), 'market and season step, half strength': lambda q: last(q) * (t(q, 1) / tstep(q) * step(q)) ** .5,
 'year ago x latest growth': grow, 'half last, half (last x market)': lambda q: (last(q) + ml(q)) / 2, 'half (last x market), half (year ago x latest growth)': lambda q: (ml(q) + grow(q)) / 2,
 'thirds: last, last x market, year ago x latest growth': lambda q: (last(q) + ml(q) + grow(q)) / 3, 'quarters: those and the average of three': lambda q: (last(q) + ml(q) + grow(q) + mean(q, 3)) / 4,
 'half last, half average of three': lambda q: (last(q) + mean(q, 3)) / 2, 'half last, half (year ago x market)': lambda q: (last(q) + my(q)) / 2, 'average of two': lambda q: mean(q, 2), 'average of three': lambda q: mean(q, 3), 'average of four': lambda q: mean(q, 4), 'average of six': lambda q: mean(q, 6),
 'tax holiday quarters: last x market; otherwise last': lambda q: ml(q) if q in HOL else last(q), 'tax holiday quarters: year ago x market; otherwise last': lambda q: my(q) if q in HOL else last(q),
 'January quarters: year ago x latest growth; otherwise last': lambda q: grow(q) if q.endswith('01') else last(q), '2015 to 2023 last; from 2024 last x market (hindsight)': lambda q: ml(q) if q > '2024' else last(q)}
say('\n4. HARDER RIVALS without the make'); say('  ' + ' ' * 60 + 'counted  last 8  we won         word')
for k, g in GEN.items(): line(k, g)
warm = {q: i for i, q in enumerate(QS)}
def sofar(q, gs, n=8):      # the rival that did best on everything already reported, from 8 quarters in; before that, last quarter
    P = [x for x in QS if x < q and when(x) <= fd(q)]; return last(q) if len(P) < n else min(gs, key=lambda g: avg(g, P))(q)
line('whichever of these had done best so far (no hindsight)', lambda q: sofar(q, [g for k, g in GEN.items() if 'hindsight' not in k]))
FE = lambda q: np.array([1, np.log(t(q, 1)), np.log(step(q)), np.log(grow(q) / last(q)), np.log(mean(q, 4) / last(q)), np.log(r(q, 1) / r(q, 2)), np.log(tstep(q))])
def fit(Q, cols):
    X = np.array([FE(q)[cols] for q in Q]); Y = np.array([R[q] / last(q) for q in Q]); f = lambda b: np.mean(np.abs(np.exp(X @ b) / Y - 1)); best = min((minimize(f, s, method='Nelder-Mead', options=dict(maxiter=20000, maxfev=20000, xatol=1e-6, fatol=1e-9)) for s in (np.zeros(len(cols)), np.full(len(cols), .2), np.full(len(cols), -.1))), key=lambda o: o.fun); return best.x
say('  Fitted with full hindsight on the 32 counted quarters themselves (nobody could have used these; a ceiling):')
for nm, c in (('market', [1]), ('market, season', [1, 2]), ('market, season, latest growth, average, last change, constant', list(range(7)))):
    b = fit(cnt, c); line('  ' + nm, lambda q: last(q) * np.exp(FE(q)[c] @ b))
say('  Learned from earlier quarters only (coefficients by least squares or least absolute miss, last quarter used until enough quarters are in):')
XX = np.array([FE(q) for q in QS]); YY = np.log([R[q] / last(q) for q in QS])
def ols(X, y): return np.linalg.lstsq(X, y, rcond=None)[0]
def lad(X, y):
    b = ols(X, y)
    for _ in range(200): w = np.maximum(abs(y - X @ b), 1e-5) ** -.5; b = ols(X * w[:, None], y * w)
    return b
def walk(c, F, n0, floor):
    B = {q: np.zeros(len(c)) if i < n0 else np.maximum(F(XX[:i][:, c], YY[:i]), floor) for i, q in enumerate(QS)}; return (lambda q: last(q) * np.exp(FE(q)[c] @ B[q])), B
for nm, c in (('season only', [2]), ('market', [1]), ('market, season', [1, 2]), ('market, latest growth', [1, 3])):
    for fn, F in (('squares', ols), ('absolute', lad)):
        for n0 in (8, 12): line(f'  {nm}; {fn}; from {n0} quarters', walk(c, F, n0, -9)[0])
        line(f'  {nm}; {fn}; from 8; no effect below zero', walk(c, F, 8, 0)[0])
B = walk([1], ols, 8, -9)[1]; say('  market effect it learned (1 = revenue moves one for one with the market):', {q: round(float(B[q][0]), 2) for q in ('2017-01', '2018-01', '2019-01', '2020-01', '2020-10', '2022-01', '2024-01', '2026-10')})
non = series([C[~C.maker.isin(['Perodua', 'Proton', 'Mazda', 'Kia', 'Peugeot', 'Xpeng'])].groupby('m').size()]); jp = series([C[C.maker.isin(['Toyota', 'Honda', 'Nissan', 'Mitsubishi'])].groupby('m').size()])
say('  Uses other makes, not ours (information only):'); line('  last x growth of all foreign makes but ours', lambda q: last(q) * non[q] / non[back(q, 1)]); line('  last x growth of Toyota, Honda, Nissan, Mitsubishi', lambda q: last(q) * jp[q] / jp[back(q, 1)])
hard = lambda Q, ks: min(((round(float(avg(GEN[k], Q)), 2), k) for k in ks))
mk = [k for k in GEN if 'market' in k or 'power' in k or 'thirds' in k or 'quarters: those' in k]; no = [k for k in GEN if k not in mk]
real = [k for k in GEN if 'hindsight' not in k]
say('  hardest on the counted quarters, market allowed:', hard(cnt, real), '; not allowed:', hard(cnt, no)); say('  hardest on the last 8, market allowed:', hard(l8, real), '; not allowed:', hard(l8, no))
say('  quarters after the last holiday quarter only (2024 on), hardest:', hard(new, GEN), 'we win', won(main, GEN[hard(new, GEN)[1]], new), 'of', len(new))
# ---------- 5. fragility
say('\n5. FRAGILITY against last quarter'); seen = ['2019-07', '2019-10', '2026-04', '2026-07', '2026-10']; Q = [q for q in cnt if q not in seen]; say(f'  without the five seen: {won(main, last, Q)}/{len(Q)}  {avg(main, Q):.2f} v {avg(last, Q):.2f}')
o = [(won(main, last, Q := [x for x in cnt if x != q]), len(Q), word(main, last, Q)) for q in cnt]; say('  each quarter removed in turn: wins', min(o)[0], 'to', max(o)[0], 'of 31; words', {x[2] for x in o})
say('  one, two, three, four wins flipped:', [word(main, last, cnt, i) for i in (1, 2, 3, 4)]); m = sorted(((mis(last, q) - mis(main, q)), q) for q in cnt if mis(main, q) < mis(last, q)); say('  narrowest wins (points):', [(q, round(float(d), 2)) for d, q in m[:5]])
for g in ('2016-10', '2017-01', '2017-04'):
    for ch in (-.05, .05):
        Z = R.copy(); Z[g] *= 1 + ch; e = lambda f: {q: abs(f(q) / Z[q] - 1) for q in cnt}; a, b = e(lambda q: main(q, RR=Z)), e(lambda q: Z[back(q, 1)]); say(f'  {g} (report missing) moved {ch:+.0%}: won {sum(a[q] < b[q] for q in cnt)}/32')
gone = {'2016-10', '2017-01', '2017-04'}; Q = [q for q in cnt if not {q, back(q, 1), back(q, 2), back(q, 3), back(q, 4)} & gone]; say(f'  without quarters touching the three missing reports: {won(main, last, Q)}/{len(Q)}  {avg(main, Q):.2f} v {avg(last, Q):.2f}')
say('  brands:')
for nm, u in {'Mazda only': series([MZ]), 'Peugeot from 8 June 2021, when it became a subsidiary': series([MZ, KI, brand('Peugeot', '2021-06-08', '2023-11-30'), XP]), 'Peugeot to 28 February 2024': series([MZ, KI, brand('Peugeot', '2021-02-01', '2024-02-28'), XP]), 'every Mazda, private imports too': series([brand('Mazda', off=False), KI, PE, XP]), 'no XPeng': series([MZ, KI, PE]), 'Kia to 31 January 2026': series([MZ, brand('Kia', '2021-04-01', '2026-01-31'), PE, XP]), 'all four makes at all times': series([MZ, brand('Kia'), brand('Peugeot'), brand('Xpeng')])}.items():
    f = lambda q: main(q, u); a = [q for q in QS if q not in cnt]; say(f'    {nm:55}{won(f, last, cnt)}/32 {avg(f, cnt):.2f}   last 8 {won(f, last, l8)}/8 {avg(f, l8):.2f}   {word(f, last)}   2020-23 {won(f, last, a)}/16 {avg(f, a):.2f}')
say('  share moved by cars:', {s: (int(won(lambda q: main(q, sh=s), last, cnt)), round(float(avg(lambda q: main(q, sh=s), cnt)), 2)) for s in (.5, .6, .7, .75, .8, .9, 1)})
short = lambda q: last(q) * (.75 * U[q] / U[back(q, 1)] + .25); say(f'  simpler form (last quarter\'s ratio) against last quarter: {won(short, last, cnt)}/32 {avg(short, cnt):.2f}; last 8 {won(short, last, l8)}/8; our form against it {won(main, short, cnt)}/32')
# ---------- 6. was it in print?
say('\n6. WAS THE COUNT IN PRINT?')
REL = {'2024-07': '2024-08-06', '2024-10': '2024-11-10', '2025-01': '2025-02-10', '2025-04': '2025-05-12', '2025-07': '2025-08-10', '2025-10': '2025-11-11', '2026-01': '2026-02-10', '2026-04': '2026-05-10', '2026-07': '2026-08-09', '2026-10': '2026-11-12'}
say('  The catalogue entry for this file was first added on 25 May 2024 (public change log of data.gov.my, GitHub). First update naming the quarter\'s last month, days after quarter end, days before results:')
say('  ', {q: ((pd.Timestamp(d) - pd.Period(q, 'M').end_time.normalize()).days, (when(q) - pd.Timestamp(d)).days) for q, d in REL.items()})
Q = list(REL); say(f'  quarters that ended after the file was open: {won(main, last, Q)}/{len(Q)}  {avg(main, Q):.2f} v {avg(last, Q):.2f}; v last x market {won(main, ml, Q)}/{len(Q)} {avg(ml, Q):.2f}; quarters before: {won(main, last, [q for q in cnt if q not in Q])}/{len(cnt) - len(Q)}')
S = lambda s, a, b: float(s[(s.index >= pd.Period(a, 'M')) & (s.index <= pd.Period(b, 'M'))].sum()); say('  Growth in Mazdas on the year before, as the company printed it at the time (from the makers\' association) / in today\'s register, %:')
for a, b, p in (('2018-01', '2018-04', 47), ('2018-01', '2018-07', 43), ('2018-01', '2018-10', 59), ('2018-01', '2018-12', 67)): say(f'    {a} to {b}: {p} / {(S(MZ, a, b) / S(MZ, a.replace("2018", "2017"), b.replace("2018", "2017")) - 1) * 100:.0f}')
NB = ours[(ours.maker == 'Mazda') & ours.model.isin(OFF - {'BT-50'})].groupby('m').size(); say('    the same without the BT-50 pick-up:', [round((S(NB, '2018-01', f'2018-{b}') / S(NB, '2017-01', f'2017-{b}') - 1) * 100) for b in ('04', '07', '10', '12')])
say('  Whole market, today\'s register as % of the association\'s total printed at the time (its total includes vans, trucks and pick-ups):')
for a, b, n in (('2018-01', '2018-12', 598714), ('2019-01', '2019-12', 604287), ('2020-01', '2020-10', 398159), ('2022-01', '2022-12', 720658), ('2023-01', '2023-12', 799731), ('2024-01', '2024-12', 816747), ('2025-01', '2025-12', 820752), ('2026-01', '2026-10', 673412)): say(f'    {a} to {b}: {S(MM, a, b) / n * 100:.1f}')
say('  Mazdas a year in today\'s register:', {y: int(S(MZ, f'{y}-01', f'{y}-12')) for y in range(2013, 2026)})
# ---------- 7. seen before the rules
say('\n7. SEEN BEFORE THE RULES (dates from idea_scout notes and request log)')
aim = {'2019-07', '2019-10', '2026-04', '2026-07', '2026-10'}; base = {back(q, 4) for q in aim}; opened = {'2025-01', '2026-01'}
for nm, S_ in (('forecast quarters compared with car counts', aim), ('and their year-ago quarters, also with car counts', aim | base), ('and quarters printed in a report opened on 18 December', aim | base | opened)):
    a, b = [q for q in cnt if q not in S_], [q for q in l8 if q not in S_]
    say(f'  {nm}: {len(S_ & set(l8))} of the last 8 seen; unseen counted {won(main, last, a)}/{len(a)}  {avg(main, a):.2f} v {avg(last, a):.2f}; unseen in the last 8 {won(main, last, b)}/{len(b)}' + (f'  {avg(main, b):.2f} v {avg(last, b):.2f}' if b else ''))
