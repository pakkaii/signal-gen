"""Independent review of the Guoco Group test, 27 December 2026. Written from frozen_choices.json and frozen_amendment.json, not from score.py.
Prints totals, win counts, dates and grades only: no figure by period, no signed miss, no average with one half left out.   review.py [outfile]"""
import collections, datetime as dt, html, io, itertools, json, pathlib, re, subprocess, sys, zipfile
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'; out = []
def say(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
mean = lambda x: sum(x) / len(x)
# a half-year is a whole number: 2 x year for January to June, 2 x year + 1 for July to December
def hid(p): return 2 * int(p[:4]) + (p[5:] == '12')
def name(h): return f"{h // 2}-{'12' if h % 2 else '06'}"
T = [hid(p) for p in json.load(open(H / 'frozen_choices.json', encoding='utf-8'))['counted']]; L8 = T[-8:]
IDX = {(i['who'], hid(i['period'])): dt.datetime.fromisoformat(i['date'] + 'T' + i['time']) for i in json.load(open(D / 'index.json', encoding='utf-8'))}
# exchange rates: HK$ per unit, average of the European Central Bank's daily rates
Z = zipfile.ZipFile(D / 'eurofxref.zip'); rows = Z.read(Z.namelist()[0]).decode().splitlines(); hd = rows[0].split(','); col = {c: hd.index(c) for c in ('HKD', 'SGD', 'GBP', 'USD')}; day = collections.defaultdict(list)
for r in rows[1:]:
    c = r.split(',')
    try: k = float(c[col['HKD']]); day[2 * int(c[0][:4]) + (int(c[0][5:7]) > 6)].append({x: k / float(c[col[x]]) for x in col})
    except ValueError: pass
def fx(cur, *halves): v = [d[cur] for h in halves for d in day[h]]; return mean(v)
# printed figures: value and year-ago column, half (6) or year (12)
VAL, AGO = {}, {}
for r in open(D / 'printed.csv', encoding='utf-8').read().splitlines()[1:]:
    w, p, m, v, a, _ = r.split(',', 5); VAL[w, hid(p), int(m)] = float(v)
    if a: AGO[w, hid(p), int(m)] = float(a)
CUR = dict(guoco='HKD', property='HKD', guocoland='SGD', rank='GBP', gl='USD')
def part(w, h):
    if (w, h, 6) in VAL: return VAL[w, h, 6] * fx(CUR[w], h)
    if (w, h, 12) in VAL and (w, h - 1, 6) in VAL: return VAL[w, h, 12] * fx(CUR[w], h - 1, h) - VAL[w, h - 1, 6] * fx(CUR[w], h - 1)
def yearago(w, h):
    """the part a year before h, on the definition used in h; the older notice where the column is missing or covers another length"""
    b, old = h - 2, part(w, h - 2); new = None
    if (w, h, 6) in AGO: new = AGO[w, h, 6] * fx(CUR[w], b)
    elif (w, h, 12) in AGO and (w, h - 1, 6) in AGO: new = AGO[w, h, 12] * fx(CUR[w], b - 1, b) - AGO[w, h - 1, 6] * fx(CUR[w], b - 1)
    return old if new is None or (old and abs(new / old - 1) >= .3) else new
OLD, JOIN = hid('2018-06'), hid('2011-06')
def main(h, first=False):
    b, back = h - 2, (lambda w: part(w, h - 2)) if first else (lambda w: yearago(w, h)); hotel = part('gl', h)
    take = part('property', b) if b <= OLD else back('guocoland')
    if b > JOIN: take += back('rank')
    if hotel is not None: take += back('gl')
    return part('guocoland', h) + part('rank', h) + (hotel or 0) + part('guoco', b) - take
A = {h: part('guoco', h) for h in range(hid('2010-06'), T[-1] + 1)}
like = {h: v + (part('rank', h) * (157 / 181 if h == JOIN else 1) if h <= JOIN else 0) for h, v in A.items()}
def rivals(h):
    S, P = [like.get(h - 2 * k) for k in range(5)], [like.get(h - k) for k in range(7)]; av = lambda v: mean([x for x in v if x is not None]); mv = lambda c, b: fx(c, h) / fx(c, b)
    pr = part('property', h - 2); e = pr * mv('SGD', h - 2) + (S[1] - pr) * mv('GBP', h - 2); g = P[1] / P[3]; g2 = (P[1] + P[2]) / (P[3] + P[4]) if P[4] else g
    sx = [None] + [S[k] and S[k] * (mv('SGD', h - 2 * k) + mv('GBP', h - 2 * k)) / 2 for k in (1, 2, 3)]
    s = {'year ago': S[1], 'year ago x latest growth': S[1] * g, 'year ago x growth of two halves': S[1] * g2, 'year ago at new rates': e, 'the same x latest growth': e * g, 'last half': P[1]}
    s.update({f'average of {n} same halves': av(S[1:n + 1]) for n in (2, 3, 4)}); s.update({f'average of {n} same halves at new rates': av(sx[1:n + 1]) for n in (2, 3)}); s.update({f'average of last {n}': av(P[1:n + 1]) for n in (2, 3, 4, 6)})
    s['RANK actual, rest flat'] = S[1] + part('rank', h) - part('rank', h - 2); j = lambda a, b: (s[a] + s[b]) / 2
    q = {'half year ago, half last half': j('year ago', 'last half'), 'half year ago, half 3 same': j('year ago', 'average of 3 same halves'), 'half year ago, half last 4': j('year ago', 'average of last 4'),
         'half year ago at new rates, half 2 same': j('year ago at new rates', 'average of 2 same halves'), 'half growth, half year ago': j('year ago x latest growth', 'year ago'), 'half growth, half 3 same': j('year ago x latest growth', 'average of 3 same halves'),
         'half RANK, half 2 same': j('RANK actual, rest flat', 'average of 2 same halves'), 'half RANK, half last 4': j('RANK actual, rest flat', 'average of last 4')}
    return s, q
ape = lambda f, h: 100 * abs(f[h] / A[h] - 1); miss = lambda f, hs: mean([ape(f, h) for h in hs]); wins = lambda f, g, hs: sum(ape(f, h) < ape(g, h) for h in hs)
def word(n, w, w8, x, y): return 'too few' if n < 12 else 'worth building' if w / n >= .7 and w8 >= 5 and x < y else 'caution' if x <= .9 * y and w / n >= .5 else 'skip'
def grade(f, g, hs=T, flip=0): return word(len(hs), wins(f, g, hs) - flip, wins(f, g, hs[-8:]) - flip, miss(f, hs), miss(g, hs))
M = {h: main(h) for h in T}; R = {h: rivals(h) for h in T}
S = {n: {h: R[h][0][n] for h in T} for n in R[T[0]][0]}; J = {n: {h: R[h][1][n] for h in T} for n in R[T[0]][1]}
show = lambda n, g: say(f'  {n:62s} miss {miss(g, T):5.1f}, last 8 {miss(g, L8):5.1f} | main won {wins(M, g, T):2d} of {len(T)}, last 8 {wins(M, g, L8)} | {grade(M, g)}')
say('(7) SCORE REBUILT'); six = S['average of last 6']; say(f'  main: miss {miss(M, T):.2f}, last 8 {miss(M, L8):.2f}'); show('average of last 6 (hardest as frozen)', six)
free = {n: g for n, g in {**S, **J}.items() if 'RANK' not in n}; fs = {n: g for n, g in S.items() if 'RANK' not in n}
say('\n(1) RIVALS WITHOUT THE SUBSIDIARIES\' NEW RESULTS (named beforehand:', len(free), 'before mixing)')
for n in sorted(free, key=lambda n: miss(free[n], T))[:6]: show(n, free[n])
def mixes(pool): return {f'{a} + {b}': {h: (pool[a][h] + pool[b][h]) / 2 for h in T} for a, b in itertools.combinations(pool, 2)}
for ttl, pool in (('singles', fs), ('singles and joins', free), ('the same with Rank\'s actual result allowed', {**S, **J})):
    X = mixes(pool); o = sorted(X, key=lambda n: miss(X[n], T)); say(f' half-and-half mixes of {ttl}: {len(X)}, grades {dict(collections.Counter(grade(M, g) for g in X.values()))}; harder than the average of 6: {sum(miss(g, T) < miss(six, T) for g in X.values())}; fewest wins for main {min(wins(M, g, T) for g in X.values())}')
    for n in o[:2]: show(n, X[n])
    n = min(X, key=lambda n: (wins(M, X[n], T), miss(X[n], T))); show('fewest wins: ' + n, X[n]); n = min(X, key=lambda n: miss(X[n], L8)); show('best on last 8: ' + n, X[n])
FM = mixes(free); HARD = min({**free, **FM}, key=lambda n: miss({**free, **FM}[n], T)); hard = {**free, **FM}[HARD]; say('  hardest of all of these:', HARD, '|', grade(M, hard), '| one win flipped:', grade(M, hard, flip=1), '| two:', grade(M, hard, flip=2), '| three:', grade(M, hard, flip=3), '| four:', grade(M, hard, flip=4))
say(' Not named beforehand (for information; can only lower):')
med = {h: sorted(like[h - k] for k in range(1, 6) if h - k in like) for h in T}; med = {h: (v[len(v) // 2] + v[(len(v) - 1) // 2]) / 2 for h, v in med.items()}; show('middle value of the last 5', med)
out23 = lambda h: not hid('2020-06') <= h <= hid('2023-12')
for n in (4, 6): show(f'average of the last {n} halves outside 2020 to 2023', {h: mean([like[k] for k in sorted((k for k in like if k < h and out23(k)), reverse=True)[:n]]) for h in T})
k = [f / 100 for f in range(80, 131)]; gs = {f: grade(M, {h: six[h] * f for h in T}) for f in k}; b = min(k, key=lambda f: miss({h: six[h] * f for h in T}, T)); say(f'  average of the last 6 moved by any one factor from 0.80 to 1.30 (stands in for price growth): grades {dict(collections.Counter(gs.values()))}; hardest factor {b:.2f}, chosen with the results known'); show('  at that factor', {h: six[h] * b for h in T})
say('\n(2) and (3) DATES (Hong Kong exchange, time stamps)')
cal = lambda w, h: (IDX['guoco', h].date() - IDX[w, h].date()).days
rk = [cal('rank', h) for h in T]; say(f'  Rank actual result before Guoco\'s report: in {sum(x > 0 for x in rk)} of {len(T)}, fewest {min(rk)} days, most {max(rk)}, middle {sorted(rk)[len(rk) // 2]}; in print by the cut-off (5 days before): {sum(x >= 5 for x in rk)}')
say('   ', ', '.join(f'{name(h)} {x}' for h, x in zip(T, rk)))
last = {h: min(cal(w, h) for w in ('rank', 'guocoland', 'gl') if (w, h) in IDX) for h in {i[1] for i in IDX if i[0] == 'guoco'} if ('rank', h) in IDX}; say('  last part before Guoco:', ', '.join(f'{name(h)} {last[h]}' for h in T), '| 14 days or more:', sum(last[h] >= 14 for h in T))
full = min((IDX['guoco', h] - max(IDX[w, h] for w in ('rank', 'guocoland', 'gl') if (w, h) in IDX)).total_seconds() / 86400 for h in T); say(f'  shortest gap with the clock: {full:.2f} days')
out24 = [h for h in last if last[h] >= 5 and out23(h) and h > hid('2011-06')]; say('  halves the rule gives, worked out again:', len(out24), '| same list:', sorted(out24) == T, '| left out for fewer than 5 days:', ', '.join(name(h) for h in sorted(last) if last[h] < 5 and out23(h)))
for n in (6, 10): ms = [h for h in T if last[h] >= n]; say(f'  asking for {n} days: {len(ms)} halves, won {wins(M, hard, ms)}, {grade(M, hard, ms)}')
say('\n(6) 2020 TO 2023'); P = [h for h in sorted(last) if last[h] >= 5 and not out23(h)]; say('  half-years ending June 2020 to December 2023 in the count:', sum(not out23(h) for h in T), '| all full years minus first halves: June 2024 holds January to June 2024 only')
allT = T + P; M2 = {**M, **{h: main(h) for h in P}}; six2 = {**six, **{h: rivals(h)[0]['average of last 6'] for h in P}}; say(f'  if the {len(P)} left-out halves with 5 days were let in: won {wins(M2, six2, allT)} of {len(allT)}, {word(len(allT), wins(M2, six2, allT), wins(M2, six2, sorted(allT)[-8:]), miss(M2, allT), miss(six2, allT))}')
say('\n(4) SEEN'); sn = [hid(p) for p in json.load(open(H / 'frozen_choices.json', encoding='utf-8'))['partly_seen_periods']]; ns = [h for h in T if h not in sn]; say(f'  of the last 8, seen or following from what was seen: {sum(h in L8 for h in sn)} (cap: 3) | without them: won {wins(M, hard, ns)} of {len(ns)}, {grade(M, hard, ns)}')
say('\n(5) AMENDMENT'); F0 = {h: main(h, True) for h in T}; say(f'  as first frozen: miss {miss(F0, T):.2f}, last 8 {miss(F0, L8):.2f}, won {wins(F0, hard, T)}, {grade(F0, hard)} | halves whose forecast moves: {sum(abs(F0[h] / M[h] - 1) > 1e-9 for h in T)}, by more than 1%: {sum(abs(F0[h] / M[h] - 1) > .01 for h in T)}, largest move under 3%: {max(abs(F0[h] / M[h] - 1) for h in T) < .03}')
g = [k for k in AGO if k[0] == 'guoco' and (k[0], k[1] - 2, k[2]) in VAL]; say(f"  Guoco's own year-ago columns equal to its older notices: {sum(abs(AGO[k] / VAL[k[0], k[1] - 2, k[2]] - 1) < .0005 for k in g)} of {len(g)}, so the rivals have nothing to restate")
say('\nFRAGILITY'); say('  one half left out, grades:', dict(collections.Counter(grade(M, hard, [h for h in T if h != x]) for x in T))); say('  two left out, grades:', dict(collections.Counter(grade(M, hard, [h for h in T if h not in x]) for x in itertools.combinations(T, 2))))
old = [h for h in T if h <= OLD]; x, y = miss(M, old), miss(hard, old); say(f'  to June 2018: won {wins(M, hard, old)} of {len(old)}, our miss {100 * (1 - x / y):.0f}% smaller (caution asks for 10%)')
say('\nREADING: figures looked up again in the saved notices')
def text(w, p): return subprocess.run(['pdftotext', '-table', '-enc', 'UTF-8', str(D / w / f'{p}.pdf'), '-'], capture_output=True).stdout.decode('utf-8', 'replace')
ok = n = 0; no = []
for (w, h, m), v in VAL.items():
    if w == 'property' or not (D / w / f'{name(h)}.pdf').exists() or h not in set(T) | {t - 1 for t in T} | {t - 2 for t in T}: continue
    if (6 if h % 2 else 12) != m: continue
    s = f'{v * 1000:,.0f}' if w in ('guoco', 'guocoland') else f'{v:,.1f}'; hit = any(s in l for l in text(w, name(h)).splitlines() if re.match(r'\s*(Statutory r|Consolidated r|Group r|R)evenue\b', l)); n += 1; ok += hit
    if not hit: no.append(w + ' ' + name(h))
say(f'  on a revenue line: {ok} of {n}; not found by script:', ', '.join(sorted(no)))
if len(sys.argv) > 1: open(H / sys.argv[1], 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
