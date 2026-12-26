"""Scores the frozen forecasts of Guoco Group's half-year revenue. Reads data/printed.csv (first-printed figures, kept local) and data/eurofxref.zip.
Fixed together with frozen_choices.json before any figure was tabled. Totals and win counts go to the screen and [outfile]; per-half detail only to data/detail.txt."""
import csv, datetime as dt, io, json, pathlib, statistics as st, sys, zipfile
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'; FC = json.load(open(H / 'frozen_choices.json', encoding='utf-8'))
z = zipfile.ZipFile(D / 'eurofxref.zip'); FX = {}
for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())):
    try: h = float(r['HKD']); FX[dt.date.fromisoformat(r['Date'])] = dict(SGD=h / float(r['SGD']), GBP=h / float(r['GBP']), USD=h / float(r['USD']), HKD=1.0)
    except ValueError: pass
def add(p, k): y, m = map(int, p.split('-')); i = y * 12 + m - 1 + 6 * k; return f'{i // 12}-{i % 12 + 1:02d}'
def rate(p, cur, months):
    y, m = map(int, p.split('-')); e = y * 12 + m; v = [x[cur] for d, x in FX.items() if e - months < d.year * 12 + d.month <= e]; return st.mean(v)
ROWS = list(csv.DictReader(open(D / 'printed.csv', encoding='utf-8'))); PR = {(r['who'], r['period'], int(r['months'])): float(r['yearago_column_m']) for r in ROWS if r['yearago_column_m']}
CUR = dict(guoco='HKD', property='HKD', rank='GBP', guocoland='SGD', gl='USD')
V = {(r['who'], r['period'], int(r['months'])): float(r['value_m']) for r in ROWS}
def half(who, p, rp=None):
    """half-year in HK$ m; rp = use the average rates of this other half (for the form without the exchange step)"""
    c = CUR[who]; q = rp or p
    if (who, p, 6) in V: return V[who, p, 6] * rate(q, c, 6)
    if (who, p, 12) in V and (who, add(p, -1), 6) in V: return V[who, p, 12] * rate(q, c, 12) - V[who, add(p, -1), 6] * rate(add(q, -1), c, 6)
    return None
def base(who, t, first=False):
    """the part's half a year before t, from the year-ago columns of this year's notices (same definition as t); the older notice if there is none or it covers another length"""
    b, c, l = add(t, -2), CUR[who], add(t, -1); old = half(who, b)
    if first or old is None: return old
    if (who, t, 6) in PR: v = PR[who, t, 6] * rate(b, c, 6)
    elif (who, t, 12) in PR and (who, l, 6) in PR: v = PR[who, t, 12] * rate(b, c, 12) - PR[who, l, 6] * rate(add(b, -1), c, 6)
    else: return old
    return v if abs(v / old - 1) < .3 else old
G = lambda p: half('guoco', p); JOIN = '2011-06'; OLD = '2018-06'
def rank_in(p): return half('rank', p) if p > JOIN else 0.0
def gl(p): return half('gl', p) or 0.0
def forms(t):
    b = add(t, -2); l = add(t, -1); gt, rt, lt = half('guocoland', t), half('rank', t), gl(t)
    parts = lambda p, old: (half('property', p) if old and p <= OLD else half('guocoland', p)) + rank_in(p) + (gl(p) if lt else 0)
    bp = lambda first: (half('property', b) if b <= OLD else base('guocoland', t, first)) + (base('rank', t, first) if b > JOIN else 0) + ((base('gl', t, first) or 0) if lt else 0)
    rem = G(b) - bp(False); F = {'MAIN': gt + rt + lt + rem, 'as first frozen: older notices for the base': gt + rt + lt + G(b) - bp(True)}
    F["side: scout's form"] = gt + rt + lt + G(b) - parts(b, False)
    F['side: property held flat under the old rule'] = (half('property', b) if t <= OLD else gt) + rt + lt + rem
    F['side: remainder of the last half'] = gt + rt + lt + G(l) - parts(l, True)
    F['B: no remainder'] = gt + rt + lt
    F['B: no GL'] = gt + rt + rem + (gl(b) if lt else 0)
    F['B: no exchange step'] = half('guocoland', t, b) + half('rank', t, b) + (half('gl', t, b) if lt else 0) + rem
    F['B: only GuocoLand changes'] = gt + LL(b) - (half('property', b) if b <= OLD else half('guocoland', b))
    F['B: only Rank changes'] = LL(b) + rt - half('rank', b)
    F['B: last year x growth of the parts'] = LL(b) * (gt + rt + lt) / (half('guocoland', b) + half('rank', b) + (gl(b) if lt else 0))
    return F
def LL(p):
    """like-for-like group half: Rank added for halves before it joined"""
    if p < '2010-06' or G(p) is None: return None
    return G(p) + (half('rank', p) * (157 / 181 if p == JOIN else 1) if p <= JOIN else 0)
def singles(t):
    S = lambda k: LL(add(t, -2 * k)); P = lambda k: LL(add(t, -k)); b = add(t, -2); R = {}
    avg = lambda f, n: st.mean([x for x in (f(k) for k in range(1, n + 1)) if x is not None])
    mv = lambda c, p: rate(t, c, 6) / rate(p, c, 6); g1 = P(1) / P(3); g2 = (P(1) + P(2)) / (P(3) + P(4)) if P(4) else g1
    pr = half('property', b); fx = pr * mv('SGD', b) + (S(1) - pr) * mv('GBP', b)
    R['same half last year'] = S(1); R['last year x latest growth'] = S(1) * g1; R['last year x growth of the last two halves'] = S(1) * g2
    R["last year at this half's exchange rates"] = fx; R['the same x latest growth'] = fx * g1; R['last half'] = P(1)
    for n in (2, 3, 4): R[f'average of {n} same halves'] = avg(S, n)
    Sx = lambda k: S(k) and S(k) * (mv('SGD', add(t, -2 * k)) + mv('GBP', add(t, -2 * k))) / 2
    for n in (2, 3): R[f'average of {n} same halves at exchange rates'] = avg(Sx, n)
    for n in (2, 3, 4, 6): R[f'average of the last {n} halves'] = avg(P, n)
    R['Rank stand-in, rest flat'] = S(1) + half('rank', t) - half('rank', b)
    J = lambda a, c: (R[a] + R[c]) / 2; s = 'same half last year'; k = 'Rank stand-in, rest flat'; g = 'last year x latest growth'
    Q = {'half last year, half last half': J(s, 'last half'), 'half last year, half average of 3 same halves': J(s, 'average of 3 same halves'), 'half last year, half average of the last 4 halves': J(s, 'average of the last 4 halves'),
         'half last year at exchange rates, half average of 2 same halves': J("last year at this half's exchange rates", 'average of 2 same halves'), 'half last year x latest growth, half last year': J(g, s),
         'half last year x latest growth, half average of 3 same halves': J(g, 'average of 3 same halves'), 'half Rank stand-in, half average of 2 same halves': J(k, 'average of 2 same halves'), 'half Rank stand-in, half average of the last 4 halves': J(k, 'average of the last 4 halves')}
    return R, Q
if __name__ == '__main__':
    out = []; pr = lambda *a: (print(*a), out.append(' '.join(map(str, a)))); T = FC['counted']; O = {t: G(t) for t in T}
    F, R, S1 = {}, {}, []
    for t in T:
        for n, v in forms(t).items(): F.setdefault(n, {})[t] = v
        a, q = singles(t); S1 = list(a)
        for n, v in {**a, **q}.items(): R.setdefault(n, {})[t] = v
    e = lambda f, t: 100 * abs(f[t] / O[t] - 1); miss = lambda f, ms: st.mean(e(f, t) for t in ms); won = lambda a, b, ms: sum(e(a, t) < e(b, t) for t in ms)
    def second(names, ms=T):
        o = sorted((n for n in names if n in S1), key=lambda n: miss(R[n], ms)); return o[0], o[1]
    a, b = second(R); R['half of the two hardest singles'] = {t: (R[a][t] + R[b][t]) / 2 for t in T}
    NR = {n: v for n, v in R.items() if 'Rank stand-in' not in n and n != 'half of the two hardest singles'}; a2, b2 = second(NR); NR['half of the two hardest singles'] = {t: (R[a2][t] + R[b2][t]) / 2 for t in T}
    def grade(A, B, ms, l8=None):
        n, w = len(ms), won(A, B, ms); l8 = ms[-8:]; x, y = miss(A, ms), miss(B, ms)
        return 'too few' if n < 12 else 'worth building (capped at caution)' if w >= .7 * n and won(A, B, l8) >= 5 and x < y else 'caution' if x <= .9 * y and w >= .5 * n else 'skip'
    M = F['MAIN']; L8 = T[-8:]; hard = min(R, key=lambda n: miss(R[n], T)); HB = R[hard]
    line = lambda ttl, A, B: pr(f'{ttl}: {grade(A, B, T)} | won {won(A, B, T)} of {len(T)} | miss {miss(A, T):.1f} v {miss(B, T):.1f} | last 8: won {won(A, B, L8)}, miss {miss(A, L8):.1f} v {miss(B, L8):.1f}')
    pr('counted half-years', len(T)); pr('hardest rival:', hard, '| two hardest singles:', a, '+', b); line('GRADE A', M, HB)
    h2 = min(NR, key=lambda n: miss(NR[n], T)); pr('without the Rank stand-in, hardest:', h2); line('  grade', M, NR[h2])
    h8 = min(R, key=lambda n: miss(R[n], L8)); pr('hardest on the last 8 alone:', h8, f'miss {miss(R[h8], L8):.1f}, main won {won(M, R[h8], L8)} of 8')
    pr('\nRivals: miss, last 8 miss, main won')
    for n in sorted(R, key=lambda n: miss(R[n], T)): pr(f'  {n:66s} {miss(R[n], T):5.1f} {miss(R[n], L8):5.1f}  {won(M, R[n], T):2d}')
    pr('\nForms that use the parts: miss, won v hardest, last 8 miss, last 8 won, main won against it')
    for n in F: pr(f'  {n:46s} {miss(F[n], T):5.1f}  {won(F[n], HB, T):2d}  {miss(F[n], L8):5.1f}  {won(F[n], HB, L8)}  {won(M, F[n], T):2d}')
    hb = min((n for n in F if n[0] == 'B'), key=lambda n: miss(F[n], T)); line('GRADE B against ' + hb, M, F[hb])
    pr('\nViews')
    old = [t for t in T if t <= OLD]; seen = FC['partly_seen_periods']; ns = [t for t in T if t not in seen]
    pr(f'  old booking rule, to June 2018: won {won(M, HB, old)} of {len(old)}, miss {miss(M, old):.1f} v {miss(HB, old):.1f}')
    pr(f'  without the 4 partly seen halves: won {won(M, HB, ns)} of {len(ns)}, miss {miss(M, ns):.1f} v {miss(HB, ns):.1f}: {grade(M, HB, ns)}')
    s15 = [t for t in T if t != '2019-12']; pr(f"  the scout's 15 halves: won {won(M, HB, s15)}: {grade(M, HB, s15)}")
    for x, n in (('-12', 'July to December'), ('-06', 'January to June')): ms = [t for t in T if t.endswith(x)]; pr(f'  {n}: won {won(M, HB, ms)} of {len(ms)}, miss {miss(M, ms):.1f} v {miss(HB, ms):.1f}')
    loo = [grade(M, HB, [x for x in T if x != t]) for t in T]; pr('  one half left out, grades:', {g: loo.count(g) for g in sorted(set(loo))})
    pr('  right side of last year:', sum((M[t] > LL(add(t, -2))) == (O[t] > LL(add(t, -2))) for t in T), 'of', len(T))
    pr('  within 5% of the figure: main', sum(e(M, t) <= 5 for t in T), '| hardest', sum(e(HB, t) <= 5 for t in T))
    sg = list(S1); pairs = [(x, y) for i, x in enumerate(sg) for y in sg[i + 1:]]; pg = [grade(M, {t: (R[x][t] + R[y][t]) / 2 for t in T}, T) for x, y in pairs]; pr('  every half-and-half pair of single rivals, grades:', {g: pg.count(g) for g in sorted(set(pg))})
    with open(D / 'detail.txt', 'w', encoding='utf-8') as f:
        for t in T: f.write(f"{t} actual {O[t]:.0f} main {M[t]:.0f} {100*(M[t]/O[t]-1):+.1f}% hardest {100*(HB[t]/O[t]-1):+.1f}% scout {100*(F[chr(115)+'ide: scout'+chr(39)+'s form'][t]/O[t]-1):+.1f}% noRem {100*(F['B: no remainder'][t]/O[t]-1):+.1f}%\n")
    if len(sys.argv) > 1: open(H / sys.argv[1], 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
