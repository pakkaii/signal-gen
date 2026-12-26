"""Independent review of c_mbm_resources, 26 December 2026. Written from frozen_choices.json; score.py, make_signal.py and make_revenue.py were not used.
Counts the raw register again, checks every segment figure against the reports on disk by a second route, rescores, tries harder rivals.
Prints percentages and counts only: no company figure goes into out_review.txt."""
import ast, functools, itertools, pathlib, re, subprocess, sys, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'; say = print
P = lambda q: pd.Period(q, 'Q'); bk = lambda q, k: str(P(q) - k); QS = [str(p) for p in pd.period_range('2014Q1', '2026Q3', freq='Q')]
# ---------- 1. register
def load(y):
    f = D / f'cars_{y}.csv'; d = pd.read_csv(f, usecols=['date_reg', 'maker'], dtype=str) if f.exists() else pd.read_parquet(D / f'cars_{y}.parquet', columns=['date_reg', 'maker'])
    return pd.DataFrame({'q': pd.to_datetime(d.date_reg).dt.to_period('Q').astype(str), 'maker': d.maker.astype(str)})
T = pd.concat([load(y) for y in range(2011, 2027)]).groupby(['q', 'maker']).size().unstack(fill_value=0).astype(float)
own = pd.read_csv(H / 'registrations.csv', index_col='quarter'); MK = ['Perodua', 'Volvo', 'Volkswagen']; M = T.sum(axis=1)
say('1. REGISTER counted again'); say('  quarters that differ from registrations.csv:', {**{m: int((T[m].reindex(own.index) != own[m]).sum()) for m in MK}, 'all makes': int((M.reindex(own.index) != own.all_makes).sum())}, 'of', len(own))
say('  Perodua as % of all cars: 2014-19', round(T.Perodua['2014Q1':'2019Q4'].sum() / M['2014Q1':'2019Q4'].sum() * 100), '; 2024 on', round(T.Perodua['2024Q1':'2026Q3'].sum() / M['2024Q1':'2026Q3'].sum() * 100))
W = T.Perodua + 20 * T.Volvo + 4 * T.Volkswagen; sh = lambda a, b: {m: round(float((T[m] * w)[a:b].sum() / W[a:b].sum() * 100)) for m, w in zip(MK, (1, 20, 4))}
say('  part of the weighted count, %: 2014-19', sh('2014Q1', '2019Q4'), '; 2024 on', sh('2024Q1', '2026Q3')); O = M - T[MK].sum(axis=1)
# ---------- 2. reported figures
V = pd.read_csv(H / 'revenue.csv', index_col='quarter'); R = V.motor.astype(float); when = pd.to_datetime(V.results_date)
def txt(f): return subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(f), '-'], capture_output=True).stdout.decode('utf8', 'replace')
F = {f.name[:6]: f for f in (D / 'old').glob('*_0.pdf') if 'A_' not in f.name}; F.update({f'{f.stem[-8:-4]}Q{int(f.stem[-4:-2]) // 3}': f for f in (D / 'reports').glob('*.pdf')})
X = {q: txt(f) for q, f in F.items()}; join = lambda s: re.sub(r'(\d)\s+,', r'\1,', s)
N = {q: {int(n.replace(',', '')) for n in re.findall(r'\d{1,3}(?:,\d{3})+', join(s))} for q, s in X.items()}
say(f'\n2. SEGMENT FIGURES against {len(X)} reports, by a second route')
a = [q for q in R.index if q >= '2012Q2' and int(R[q]) not in N[q]]; say('  first print not found as a number in its own report:', a)
ytd = {}; miss_y = []
for q in R.index:
    if q < '2013Q1' or q.endswith('Q1'): continue
    s = sum(int(R[f'{q[:4]}Q{k}']) for k in range(1, int(q[-1]) + 1)); near = min(N[q], key=lambda n: abs(n - s)); ytd[q] = (near / s - 1) * 100
    if s not in N[q]: miss_y.append((q, round(ytd[q], 2)))
say(f'  sum of the year\'s first prints stands in the same report as a year-to-date figure: {len(ytd) - len(miss_y)} of {len(ytd)}; not found (nearest number, % off):', miss_y)
MON = 'JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER'.split(); dd = {}
for q, s in X.items():
    m = re.findall(r'DATED?\s*:?\s*(\d{1,2})(?:ST|ND|RD|TH)?\s+([A-Z]+),?\s+(20\d\d)', s.upper()); dd[q] = pd.Timestamp(int(m[-1][2]), MON.index(m[-1][1]) + 1, int(m[-1][0])) if m else None
say('  date printed at the foot of the report against the date used, where different (days):', {q: int((when[q] - d).days) for q, d in dd.items() if d is not None and q >= '2012Q2' and when[q] != d}, '; no date found:', [q for q, d in dd.items() if d is None])
# ---------- 3. score
fd = lambda q: P(q).end_time.normalize() + pd.Timedelta(days=10); r = lambda q, k: R[bk(q, k)]
for q in QS: assert when[q] > fd(q) and all(when[bk(q, k)] <= fd(q) for k in range(1, 9) if bk(q, k) in R.index)
av = lambda q, i, j, S=R: np.mean([S[bk(q, k)] for k in range(i, j + 1)])
def f4(S, s=1.0): return lambda q: av(q, 1, 4) * (s * S[q] / av(q, 1, 4, S) + 1 - s)
ours = f4(W); cnt = [q for q in QS if not '2020' <= q[:4] <= '2023']; l8 = QS[-8:]; new = [q for q in cnt if q > '2024']; old = [q for q in cnt if q < '2020']; TAX = {'2015Q1', '2015Q2', '2018Q2', '2018Q3', '2018Q4'}
mis = lambda f, q: abs(f(q) / R[q] - 1) * 100; avg = lambda f, Q: float(np.mean([mis(f, q) for q in Q])); won = lambda f, g, Q: sum(mis(f, q) < mis(g, q) for q in Q)
def word(w, n, a, b, e): return 'worth building' if w / n >= .7 and e >= 5 and a < b else 'caution' if w / n >= .5 and a <= .9 * b else 'skip'
def judge(f, g, Q=cnt, flip=0): return word(won(f, g, Q) - flip, len(Q), avg(f, Q), avg(g, Q), won(f, g, l8))
def line(nm, g, f=ours): say(f'  {nm:66}{avg(g, cnt):6.2f}{avg(g, l8):7.2f}{avg(g, new):7.2f}   {won(f, g, cnt):2}/{len(cnt)}  {won(f, g, l8)}/8  {won(f, g, new):2}/{len(new)}  {judge(f, g)}')
a4 = functools.lru_cache(None)(lambda q: av(q, 1, 4)); m4 = f4(M)
say('\n3. SCORE'); PQ = pd.read_csv(D / 'periods_motor_first.csv', index_col='quarter')
say('  largest difference from the tester\'s forecasts, %: ours', round(max(abs(ours(q) / PQ.form[q] - 1) for q in QS) * 100, 6), '; average of four', round(max(abs(a4(q) / PQ.S_avg4[q] - 1) for q in QS) * 100, 6), '; whole market', round(max(abs(m4(q) / PQ.M_avg4[q] - 1) for q in QS) * 100, 6))
for nm, g in (('average of the last four', a4), ('whole market, same formula', m4)):
    say(f'  against {nm}:', judge(ours, g)); [say(f'    {n:22}{won(ours, g, Q):3} of {len(Q)}  {avg(ours, Q):.2f} v {avg(g, Q):.2f}') for n, Q in (('counted', cnt), ('last 8', l8), ('before 2020', old), ('2024 on', new), ('counted, no tax quarters', [q for q in cnt if q not in TAX]), ('all 51', QS))]
# ---------- 4. rivals without registrations
gr = lambda q: r(q, 4) * r(q, 1) / r(q, 5)
def step(q, n=9):       # usual size of this quarter against the four before it, all earlier years in print
    return float(np.exp(np.mean([np.log(R[bk(q, 4 * j)] / av(bk(q, 4 * j), 1, 4)) for j in range(1, n) if bk(q, 4 * j + 4) in R.index])))
def ses(a): 
    def f(q):
        l = R['2011Q4']; k = '2012Q1'
        while k < q: l = a * R[k] + (1 - a) * l; k = bk(k, -1)
        return l
    return f
HOL = {'2015Q1', '2015Q2', '2018Q2', '2018Q3', '2020Q2', '2020Q3', '2020Q4', '2021Q2', '2021Q3', '2021Q4', '2022Q1', '2022Q2', '2022Q3', '2022Q4', '2023Q1'}      # tax rush, slump or closure
def clean(q): x = [r(q, k) for k in range(1, 9) if bk(q, k) not in HOL and bk(q, k) in R.index][:4]; return np.mean(x) if len(x) >= 2 else a4(q)
EID = {2012: 3, 2013: 3, 2014: 3, 2015: 3, 2016: 3, 2017: 2, 2018: 2, 2019: 2, 2020: 2, 2021: 2, 2022: 2, 2023: 2, 2024: 2, 2025: 1, 2026: 1}
S = {'last': lambda q: r(q, 1), 'year ago': lambda q: r(q, 4), 'year ago x latest growth': gr, 'average of same quarter, two years': lambda q: (r(q, 4) + r(q, 8)) / 2, 'half last, half year ago': lambda q: (r(q, 1) + r(q, 4)) / 2,
 'average of 2': lambda q: av(q, 1, 2), 'average of 3': lambda q: av(q, 1, 3), 'average of 4': a4, 'average of 5': lambda q: av(q, 1, 5), 'average of 6': lambda q: av(q, 1, 6), 'average of 8': lambda q: av(q, 1, 8),
 'middle two of the last four': lambda q: np.median([r(q, k) for k in range(1, 5)]), 'smoothed, weight 0.3 on the latest': ses(.3), 'smoothed, weight 0.5': ses(.5),
 'average of 4 x usual season, all years': lambda q: a4(q) * step(q), 'the same, half strength': lambda q: a4(q) * step(q) ** .5, 'average of 4 with half of the latest growth': lambda q: a4(q) * (a4(q) / av(q, 2, 5)) ** .5, 'average of 4 x growth of that average': lambda q: a4(q) ** 2 / av(q, 2, 5),
 'half average of 4, half year ago': lambda q: (a4(q) + r(q, 4)) / 2, 'half average of 4, half two-year average': lambda q: (a4(q) + (r(q, 4) + r(q, 8)) / 2) / 2, 'half average of 4, half year ago x latest growth': lambda q: (a4(q) + gr(q)) / 2,
 'last four quarters without tax rush, slump or closure': clean}
say('\n4. HARDER RIVALS without registrations'); HD = '  ' + ' ' * 64 + 'counted last 8 2024on  we won: counted, last 8, 2024 on; word'; say(HD); [line(k, g) for k, g in S.items()]
def design(q, kind):
    x = [1.0]; n = int(q[-1])
    if 'season' in kind: x += [float(n == k) for k in (2, 3, 4)]
    if 'eid' in kind: x += [float(EID[int(q[:4])] == n)]
    if 'M' in kind: x += [np.log(M[q] / av(q, 1, 4, M))]
    if 'W' in kind: x += [np.log(W[q] / av(q, 1, 4, W))]
    return x[(0 if 'const' in kind or 'season' in kind else 1):] 
dz = functools.lru_cache(None)(design)
def learn(kind, n0=8, shrink=0.0):      # least squares on log(revenue / average of four), earlier quarters only; average of four until n0 are in
    @functools.lru_cache(None)
    def f(q):
        H_ = [str(p) for p in pd.period_range('2012Q4', P(q) - 1, freq='Q')]
        if len(H_) < n0: return a4(q)
        A = np.array([dz(h, kind) for h in H_]); y = np.array([np.log(R[h] / a4(h)) for h in H_]); b = np.linalg.pinv(A.T @ A + shrink * np.eye(A.shape[1])) @ (A.T @ y); return a4(q) * float(np.exp(np.array(design(q, kind)) @ b))
    return f
for k, g in (('learned season', learn(('season',))), ('learned season, pulled to zero', learn(('season',), shrink=4)), ('learned season and Eid', learn(('season', 'eid'))), ('learned season and Eid, pulled to zero', learn(('season', 'eid'), shrink=4)), ('learned Eid only', learn(('const', 'eid')))): line(k, g)
say('  Tax holidays with sizes known only afterwards (June to August 2018 up, April to June 2015 down; quarters after them judged without them):')
for u in (.05, .10, .15):
    line(f'    2018Q2, Q3 up {u:.0%}, 2015Q2 down {2 * u:.0%}, else average of 4', lambda q: a4(q) * (1 + u if q in ('2018Q2', '2018Q3') else 1 - 2 * u if q == '2015Q2' else 1)); line('    the same on the averages without odd quarters', lambda q: clean(q) * (1 + u if q in ('2018Q2', '2018Q3') else 1 - 2 * u if q == '2015Q2' else 1))
def search(pool, n):
    A = {k: np.array([g(q) / R[q] for q in cnt]) for k, g in pool.items()}; E = sorted((float(np.abs(np.mean([A[k] for k in c], axis=0) - 1).mean() * 100), c) for m in range(1, n + 1) for c in itertools.combinations(A, m)); return E
E = search({**S, 'learned season': learn(('season',)), 'learned season and Eid': learn(('season', 'eid'))}, 3); c = E[0][1]; Z = {**S, 'learned season': learn(('season',)), 'learned season and Eid': learn(('season', 'eid'))}; ZA = {k: [g(q) / R[q] for q in cnt] for k, g in Z.items()}; mix = lambda q: np.mean([Z[k](q) for k in c])
say(f'  Best of {len(E)} averages of one to three of these, picked with hindsight:', ' + '.join(c)); line('    that mix', mix); say(f'  A rival needs a miss below {avg(ours, cnt) / .9:.2f} to turn caution into skip. Mixes that reach it: {sum(e[0] < avg(ours, cnt) / .9 for e in E)}; mixes we beat in fewer than half:', sum(sum(abs(ours(q) / R[q] - 1) < abs(np.mean([ZA[k][i] for k in cc]) - 1) for i, q in enumerate(cnt)) < 17.5 for _, cc in E[:300]), 'of the best 300')
# ---------- 5. rivals with the whole market
say('\n5. RIVALS THAT COUNT ALL CARS, no make'); say(HD)
for s in (1, .9, .8, .75, .7, .6, .5, .4, .3): line(f'average of 4, {s:.0%} of it moving with all cars', f4(M, s))
line('last quarter x all cars', lambda q: r(q, 1) * M[q] / M[bk(q, 1)]); line('last quarter, 75% moving with all cars', lambda q: r(q, 1) * (.75 * M[q] / M[bk(q, 1)] + .25)); line('half average of 4, half average of 4 x all cars / their average of 4 (= 50%)', f4(M, .5))
line('learned strength of all cars', learn(('M',))); line('learned strength of all cars and season', learn(('M', 'season'))); line('learned strength of all cars, season and Eid', learn(('M', 'season', 'eid')))
line('strength that did best so far (0% to 100%)', lambda q: f4(M, min(np.arange(0, 1.01, .1), key=lambda s: avg(f4(M, s), [str(p) for p in pd.period_range('2012Q4', P(q) - 1, freq='Q')])))(q))
Y = {**Z, 'all cars 100%': m4, 'all cars 75%': f4(M, .75), 'all cars 50%': f4(M, .5), 'last quarter x all cars': lambda q: r(q, 1) * M[q] / M[bk(q, 1)], 'year ago x all cars': lambda q: r(q, 4) * M[q] / M[bk(q, 4)], 'learned all cars': learn(('M',))}
E2 = search(Y, 3); c2 = E2[0][1]; mix2 = lambda q: np.mean([Y[k](q) for k in c2]); say(f'  Best of {len(E2)} averages of one to three, all cars allowed, picked with hindsight:', ' + '.join(c2)); line('    that mix', mix2)
YA_ = {k: np.array([g(q) / R[q] for q in cnt]) for k, g in Y.items()}; u = np.array([abs(ours(q) / R[q] - 1) for q in cnt]); lim = avg(ours, cnt) / .9; w2 = [int((u < abs(np.mean([YA_[k] for k in cc], axis=0) - 1)).sum()) for _, cc in E2]
say(f'  Mixes that would turn caution into skip: by miss {sum(e[0] < lim for e in E2)}, by wins {sum(w < 17.5 for w in w2)} of {len(E2)}')
say('  Like for like: our cars and all cars at the same strength (we won, our miss, their miss, last 8, 2024 on, word):')
for s in (1, .9, .8, .75, .7, .6, .5):
    f, g = f4(W, s), f4(M, s); say(f'    {s:.0%}: {won(f, g, cnt)}/35  {avg(f, cnt):.2f} v {avg(g, cnt):.2f}  last 8 {won(f, g, l8)}  {avg(f, l8):.2f} v {avg(g, l8):.2f};  2024 on {won(f, g, new)}/11  {avg(f, new):.2f} v {avg(g, new):.2f}  {judge(f, g)}')
say('  Against the average of 4:', '; '.join(f'all cars at {s:.0%}: {won(f4(M, s), a4, cnt)}/35, {avg(f4(M, s), cnt):.2f}, last 8 {won(f4(M, s), a4, l8)} {judge(f4(M, s), a4)}' for s in (1, .75, .6, .5)))
say('  2024 on, every rival with a smaller miss than ours:', sorted([(round(avg(g, new), 2), k) for k, g in {**S, **{f'all cars {s:.0%}': f4(M, s) for s in (1, .75, .5)}}.items() if avg(g, new) < avg(ours, new)]))
# is the last-years result more than luck?
d = np.array([mis(m4, q) - mis(ours, q) for q in new]); rng = np.random.default_rng(1); b = rng.choice(d, (20000, len(d))).mean(axis=1); say(f'  2024 on, all cars less ours: {d.mean():+.2f} points; redrawing the 11 quarters gives {np.percentile(b, 5):+.2f} to {np.percentile(b, 95):+.2f}')
d = np.array([mis(m4, q) - mis(ours, q) for q in old]); b = rng.choice(d, (20000, len(d))).mean(axis=1); say(f'  before 2020: {d.mean():+.2f} points; {np.percentile(b, 5):+.2f} to {np.percentile(b, 95):+.2f}')
co = lambda A, Q: round(float(np.corrcoef([np.log(A[q] / av(q, 1, 4, A)) for q in Q], [np.log(R[q] / a4(q)) for q in Q])[0, 1]), 2)
say('  correlation with revenue against its last four, before 2020 / 2024 on: our cars', co(W, old), co(W, new), '; Perodua', co(T.Perodua, old), co(T.Perodua, new), '; all cars', co(M, old), co(M, new), '; makes not sold', co(O, old), co(O, new))
# ---------- 6. weights
say('\n6. WEIGHTS (Volvo, Volkswagen) against the average of 4'); G = {}
for v in (0, 1, 5, 10, 15, 20, 25, 30, 40):
    for k in (0, 1, 2, 3, 4, 5, 6, 8): f = f4(T.Perodua + v * T.Volvo + k * T.Volkswagen); G[v, k] = (won(f, a4, cnt), avg(f, cnt), won(f, a4, l8), judge(f, a4), won(f, m4, cnt), judge(f, m4), won(f, m4, new))
g = pd.DataFrame(G, index=['won', 'miss', 'last8', 'word', 'wonM', 'wordM', 'newM']).T
say(f'  {len(g)} pairs: wins {g.won.min()} to {g.won.max()}, miss {g.miss.min():.2f} to {g.miss.max():.2f}, last 8 {g.last8.min()} to {g.last8.max()}; words', g.word.value_counts().to_dict(), '; against all cars: wins', g.wonM.min(), 'to', g.wonM.max(), g.wordM.value_counts().to_dict(), '; 2024 on wins', g.newM.min(), 'to', g.newM.max(), 'of 11')
say('  every make at 1:', tuple(x if isinstance(x, str) else round(float(x), 2) for x in G[1, 1])); say('  pairs that meet every mark:', [k for k in G if G[k][3] == 'worth building'])
# ---------- 7. fragility, print dates, seen
say('\n7. FRAGILITY'); say('  wins flipped, against average of 4:', {i: judge(ours, a4, flip=i) for i in (0, 1, 6, 7)}, '; against all cars:', {i: judge(ours, m4, flip=i) for i in (0, 1, 3, 4)})
for nm, g in (('average of 4', a4), ('all cars', m4)): w = [judge(ours, g, [x for x in cnt if x != q]) for q in cnt]; say(f'  one quarter removed, against {nm} (rival held fixed):', {x: w.count(x) for x in set(w)})
nar = sorted((mis(a4, q) - mis(ours, q), q) for q in cnt); say('  closest quarters against the average of 4 (points, + we won):', [(q, round(float(x), 2)) for x, q in sorted(nar, key=lambda t: abs(t[0]))[:6]])
pv = pd.read_csv(D / 'revenue_all.csv', index_col='quarter').motor_prev      # fourth quarters as reprinted in the next report
def lt(q, k): z = bk(q, k); n = bk(z, -1); return float(pv[n]) if k >= 2 and z.endswith('Q4') and n in pv.index and pd.notna(pv[n]) and abs(pv[n] / R[z] - 1) < .15 else R[z]
la = lambda q: np.mean([lt(q, k) for k in range(1, 5)]); lo = lambda q: la(q) * W[q] / av(q, 1, 4, W); lm = lambda q: la(q) * M[q] / av(q, 1, 4, M)
say(f'  past fourth quarters as reprinted in the next report (in print by then): {won(lo, la, cnt)}/35 {avg(lo, cnt):.2f} v {avg(la, cnt):.2f}, last 8 {won(lo, la, l8)} {judge(lo, la)}; against all cars {won(lo, lm, cnt)}/35 v {avg(lm, cnt):.2f}')
say('  results in days after the forecast date: shortest', min((when[q] - fd(q)).days for q in QS), ', median', int(np.median([(when[q] - fd(q)).days for q in QS])))
for k in (5, 15, 20): say(f'  forecast date {k} days after quarter end: earlier results still all in print:', all(when[bk(q, 1)] <= P(q).end_time.normalize() + pd.Timedelta(days=k) for q in QS), ', all before the results:', all(when[q] > P(q).end_time.normalize() + pd.Timedelta(days=k) for q in QS))
REL = {'2024Q2': '2024-07-04', '2024Q3': '2024-10-12', '2024Q4': '2025-01-07', '2025Q1': '2025-04-10', '2025Q2': '2025-07-11', '2025Q3': '2025-10-10', '2025Q4': '2026-01-10', '2026Q1': '2026-04-02', '2026Q2': '2026-07-10', '2026Q3': '2026-10-10'}
say('  open file: first added 25 May 2024. Last month of the quarter first posted, days after quarter end / days before results:', {q: ((pd.Timestamp(d) - P(q).end_time.normalize()).days, (when[q] - pd.Timestamp(d)).days) for q, d in REL.items()})
Q = list(REL); say(f'  quarters ended after the file was open: {won(ours, a4, Q)}/{len(Q)} {avg(ours, Q):.2f} v {avg(a4, Q):.2f}; against all cars {won(ours, m4, Q)}/{len(Q)} {avg(ours, Q):.2f} v {avg(m4, Q):.2f}; quarters before: {won(ours, a4, [q for q in cnt if q not in Q])}/{len(cnt) - len(Q)}')
for nm, s in (('2015Q2 and 2026Q3 (set beside Perodua sales)', {'2015Q2', '2026Q3'}), ('those, 2026Q2, 2015Q1 (their bases) and 2026Q1 (in the nine-month sum)', {'2015Q2', '2026Q3', '2026Q2', '2015Q1', '2026Q1'}), ('those and all of 2016 (press figures, quarters not named)', {'2015Q2', '2026Q3', '2026Q2', '2015Q1', '2026Q1', '2016Q1', '2016Q2', '2016Q3', '2016Q4'})):
    Q = [q for q in cnt if q not in s]; e = [q for q in l8 if q not in s]; say(f'  seen: {nm}; without them {won(ours, a4, Q)}/{len(Q)} {avg(ours, Q):.2f} v {avg(a4, Q):.2f}; of the last 8, unseen {won(ours, a4, e)}/{len(e)}')
say('  the "20.2% fall" quoted for April to June 2015 is on the quarter before, not on the year:', round(R['2015Q2'] / R['2015Q1'] * 100 - 100, 1) == -20.2, round(R['2015Q2'] / R['2014Q2'] * 100 - 100, 1) != -20.2)
# ---------- 8. can the private figures be rebuilt from tracked files?
say('\n8. WHAT THE TRACKED FILES GIVE AWAY')
src = (H / 'make_revenue.py').read_text(encoding='utf8'); EY = ast.literal_eval(re.search(r'EYE = (\{.*?\})', src)[1]); YA = ast.literal_eval(re.search(r'YAGO = (\{.*?\})', src)[1]); typed = {}
for q, (x, y) in EY.items(): typed[q] = x; typed.setdefault(bk(q, 4), y)
for q, y in YA.items(): typed.setdefault(bk(q, 4), y)
say('  make_revenue.py holds typed segment revenue for', len(typed), 'quarters:', sorted(typed))
def chain(f, known, truth):      # start with four equal quarters in 2013, roll forward, then one scale from the known figures
    t = pd.DataFrame([l.split()[:4] for l in (H / f).read_text(encoding='utf8').splitlines() if re.match(r'\s*20\d\dQ\d\s', l)], columns=['q', 'lead', 'f', 's']).set_index('q').s.astype(float); g_ = {f'2013Q{k}': 1.0 for k in range(1, 5)}
    for q in t.index: g_[q] = np.mean([g_[bk(q, k)] for k in range(1, 5)]) / (1 + t[q] / 100)
    c_ = np.median([v / g_[q] for q, v in known.items()]); e = {q: abs(g_[q] * c_ / truth[q] - 1) * 100 for q in t.index if q not in known}
    return ', '.join(f'{y}: middle error {np.median([v for q, v in e.items() if a_ <= q[:4] <= b_]):.2f}%, largest {max(v for q, v in e.items() if a_ <= q[:4] <= b_):.2f}%' for y, a_, b_ in (('2014', '2014', '2014'), ('2015 to 2017', '2015', '2017'), ('2018 on', '2018', '2026')))
say('  out_first.txt percentages plus those typed figures rebuild the segment:', chain('out_first.txt', typed, R))
say('  the same with one published figure only (2015Q2):', chain('out_first.txt', {'2015Q2': R['2015Q2']}, R)); say('  out_group_first.txt with one published group figure (2015Q2):', chain('out_group_first.txt', {'2015Q2': V.group['2015Q2']}, V.group))
for p in ('review.py', 'results.md', 'out_checks.txt', 'checks.py', 'requests_log.csv', 'frozen_choices.json', 'out_first.txt', 'out_group_first.txt', 'out_motor_restated.txt', 'out_group_restated.txt', 'make_revenue.py'):
    s = (H / p).read_text(encoding='utf8'); fig = {int(x) for x in R} | {int(x) for x in V.group}; n = sum(1 for x in fig if re.search(rf'(?<!\d){x}(?!\d)', s) or f'{x:,}' in s); say(f'  {p:26} exact figures inside: {n}')
