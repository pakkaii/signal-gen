"""Independent review: own code, nothing imported from score.py.   review.py > out_review.txt
1 inputs read again from the papers; 2 score rebuilt; 3 rivals of review_candidates.md; 4 robustness.  Prints no growth rate."""
import bisect, pathlib, re, zipfile, io, csv, datetime as dt, hashlib
from statistics import mean
H = pathlib.Path(__file__).resolve().parent; T = H.parent / 'c_luk_fook/data/txt'; CT = H.parent / 'c_chow_tai_fook'
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig'))); fl = lambda s: float(s) if s not in ('', None) else None
rev = {r['half']: {k: fl(r[k]) for k in ('value', 'rh', 'rm', 'wh', 'wm', 'lic')} | {'day': dt.date.fromisoformat(r['release_date'])} for r in rd(H / 'revenue.csv')}
G = {r['quarter']: {k: (v if k in ('quarter', 'link') else dt.date.fromisoformat(v) if k == 'notice' and v else fl(v)) for k, v in r.items()} for r in rd(H / 'data/growth.csv')}
C = {r['quarter']: r | {'notice': dt.date.fromisoformat(r['notice']), 'ml': float(r['ml']), 'other': float(r['other'])} for r in rd(H / 'data/ctf_growth.csv')}
print('== 0. Fingerprints'); fp = dict(l.split(' *')[::-1] for l in (H / 'inputs_fingerprints.txt').read_text().splitlines() if ' *' in l)
print({k: hashlib.sha256((H / 'data' / k).read_bytes()).hexdigest() == v for k, v in fp.items()}, '| Chow Tai Fook table same as in its own study:', (H / 'data/ctf_growth.csv').read_bytes() == (CT / 'data/growth.csv').read_bytes())

print('\n== 1a. Revenue read again from the results papers'); n = lambda s: int(s.replace(',', '')); tot, blk = {}, {}
for f in sorted(T.glob('results_lf_*')):
    d = f.name.split('_')[2]
    if d < '20101101': continue
    x = re.sub(r'[ \t]+', ' ', f.read_text(encoding='utf-8')); half = int(d[4:6]) > 8; per = d[:4] + ('-09' if half else '-03')
    m = re.search(r'^(?:Revenue|Turnover)(?: \d+)? ([\d,]{9,}) ([\d,]{9,})', x, re.M); tot[per] = n(m[1]); L = x.split('\n')
    i = next((i for i, l in enumerate(L) if re.match(r'Sales to external customers ([\d,]{7,} ){2}[\d,]{5,} [\d,]{7,} – –', l)), None)
    if i is None: continue
    a = [n(v) for v in re.findall(r'\d[\d,]{3,}', L[i])]; s = next((re.findall(r'\d[\d,]{3,}', l) for l in L[i + 1:i + 3] if 'bullion' in l or re.match(r'– – [\d,]{4,}', l)), None); s = n(s[0]) if s else None
    blk[per] = (a[0], a[1], a[2], a[3], s, a[4])
bad = []; ok = 0; year = lambda h: h.endswith('-03'); bk = lambda h, k=1: (lambda z: f'{z // 2}-{"09" if z % 2 else "03"}')(2 * int(h[:4]) + (h[5:] == '09') - k)
for h, r in rev.items():
    v = tot[h] - (tot[bk(h)] if year(h) else 0) if h in tot and (not year(h) or bk(h) in tot) else None
    if v is None: bad.append((h, 'not read'))
    elif abs(v / 1000 - r['value']) > .002: bad.append((h, v))
    else: ok += 1
print(f'totals: {ok} of {len(rev)} half-years agree (October to March = year less first half); not agreeing or not read: {bad}')
ok, bad = 0, []
for h, r in rev.items():
    if r['rh'] is None or h not in blk or (year(h) and bk(h) not in blk): 
        if r['rh'] is not None: bad.append(h)
        continue
    a, b = blk[h], blk[bk(h)] if year(h) else (0,) * 6
    good = all(abs((a[i] - b[i]) / 1000 - r[k]) < .002 for i, k in ((0, 'rh'), (1, 'rm'), (3, 'wm'))); ok += good
    if not good: bad.append((h, 'differs'))
print(f'retail Hong Kong, retail Mainland, wholesale Mainland: {ok} half-years agree; not read by my reader: {bad}'); chk = [h for h, r in rev.items() if r['rh'] is not None and abs(sum(r[k] for k in ('rh', 'rm', 'wh', 'wm', 'lic')) - r['value']) > .01]; print('halves whose five parts do not add up:', chk)

print('\n== 1b. Updates read again (own reader)'); good, diff, blank = {}, [], {}
def cmp(q, c, v):
    t = G[q][c]
    if t is None: blank[c] = blank.get(c, 0) + 1
    elif abs(t - v) < .51: good[c] = good.get(c, 0) + 1
    else: diff.append((q, c))
pct = r'([-+−]?\d+(?:\.\d)?) ?[%％]'; val = lambda s: float(s.replace('−', '-').replace('+', ''))
for q, g in G.items():
    if not g['notice']: continue
    x = next(T.glob(f'updates_lf_{g["notice"]:%Y%m%d}*')).read_text(encoding='utf-8'); y = re.sub(r'\s+', ' ', x)
    if '2014Q2' <= q <= '2019Q3':
        for c, w in (('sss_all', 'Overall'), ('sss_hk', 'Hong Kong & Macau'), ('sss_ml', 'Mainland China')):
            m = re.search(w + ' ' + pct, y); cmp(q, c, val(m[1])) if m else diff.append((q, c, 'not read'))
    if q >= '2023Q3':
        for c, w in (('rev', 'Retailing Revenue'), ('rsv', 'RSV'), ('sss', 'SSS')):
            m = re.search(rf'(?<![A-Za-z] ){w} {pct} {pct} {pct}', y) or re.search(rf'{w} {pct} {pct} {pct}', y)
            if not m: diff.append((q, c, 'not read')); continue
            for i, k in ((1, 'all'), (2, 'hk'), (3, 'ml')):
                if f'{c}_{k}' in g: cmp(q, f'{c}_{k}', val(m[i]))
    if q <= '2019Q2':
        a = re.search(r'includ\w+ (\d+) (?:shops )?(?:in|on) (?:the )?Mainland, (\d+) (?:shops )?in Hong Kong,? (?:and )?(\d+) (?:shops )?in Macau', y); b = re.search(r'includ\w+ (\d+) shops in Hong Kong, (\d+) shops in Macau, (\d+) shops on the Mainland', y)
        if a: cmp(q, 'shops_ml', int(a[1])); cmp(q, 'shops_hk', int(a[2]) + int(a[3]))
        elif b: cmp(q, 'shops_ml', int(b[3])); cmp(q, 'shops_hk', int(b[1]) + int(b[2]))
        else: diff.append((q, 'shops own', 'not read'))
        m = re.search(r'with ([\d,]+) licensed shops (?:in|on)', y) or re.search(r'licensed shops of ([\d,]+) in Mainland', y) or re.search(r'Mainland and Korea had ([\d,]+) shops', y); cmp(q, 'shops_lic', n(m[1])) if m else diff.append((q, 'shops_lic', 'not read'))
    elif q <= '2022Q3':
        m = re.search(r'Total Self-operated [-+–\d]+ (\d+) Licensed [-+–\d]+ ([\d,]+)', y)
        if m: cmp(q, 'shops_ml', int(m[1])); cmp(q, 'shops_lic', n(m[2]))
        else: diff.append((q, 'shops 2019-22', 'not read'))
print('agree:', good, '=', sum(good.values())); print('differ or not read:', diff); print('printed but blank in the table:', blank)
print('dates: every notice date is in the address of its paper:', all(f'{g["notice"]:%Y%m%d}' in g['link'].split('/')[-1] or f'{g["notice"]:%Y/%m%d}' in g['link'] for g in G.values() if g['notice']))

print('\n== 2. Score rebuilt'); W = lambda a, b: None if a is None or b is None else a * b; up = lambda v: None if v is None else 1 + v / 100
qs = lambda h: (h[:4] + 'Q2', h[:4] + 'Q3') if h[5:] == '09' else (f'{int(h[:4]) - 1}Q4', h[:4] + 'Q1'); ya = lambda q: f'{int(q[:4]) - 1}{q[4:]}'; pick = lambda *a: next((v for v in a if v is not None), None)
def rates(q, drop=''):
    g = G[q]; sh = lambda c: 1 if drop == 'shops' else None if g[c] is None or G[ya(q)][c] is None else g[c] / G[ya(q)][c]
    if drop == 'rev': return [up(g['sss_hk']), up(g['sss_ml']), up(g['sss_ml'])]
    a, b = pick(up(g['rev_hk']), W(up(g['sss_hk']), sh('shops_hk'))), pick(up(g['rev_ml']), W(up(g['sss_ml']), sh('shops_ml')))
    c = pick(up(g['rsv_ml']), W(pick(up(g['sss_lic']), up(g['sss_ml'])), sh('shops_lic')))
    if drop == 'two':
        z = lambda q: G[q]['shops_ml'] + G[q]['shops_lic']; b = c = pick(up(g['rsv_ml'])) or up(g['sss_ml']) * z(q) / z(ya(q))
    return [a, b, b if drop == 'lic' else c]
part = lambda h: (lambda r: (r['rh'] + r['wh'], r['rm'], r['wm'] + r['lic']))(rev[bk(h, 2)])
def ours(h, drop='', use=(0, 1)): return sum(p * mean(rates(qs(h)[i], drop)[k] for i in use) for k, p in enumerate(part(h)))
z = zipfile.ZipFile(H / 'data/eurofxref-hist.zip'); fx = {}
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))):
    try: rate = float(r['HKD']) / float(r['CNY'])
    except ValueError: continue
    fx.setdefault(f'{r["Date"][:4]}Q{(int(r["Date"][5:7]) + 2) // 3}', []).append(rate)
fx = {k: mean(v) for k, v in fx.items()}; gold = {r['month']: float(r['hkd']) for r in rd(H / 'data/gold.csv')}
def gp(h):
    y, m = int(h[:4]), int(h[5:]); return mean(gold[f'{y if m - i > 0 else y - 1}-{(m - i - 1) % 12 + 1:02d}'] for i in range(6))
vat = lambda y, m: .17 if (y, m) < (2018, 5) else .16 if (y, m) < (2019, 4) else .13
def vf(q): y, k = int(q[:4]), int(q[5]); return mean((1 + vat(y - 1, m)) / (1 + vat(y, m)) for m in range(3 * k - 2, 3 * k + 1))
def peer(h, way='', use=(0, 1)):
    a, o, l = part(h); f = lambda q: (1 + C[q]['ml'] / 100) * (fx[q] / fx[ya(q)] if 'fx' in way and C[q]['basis'] == 'local' else 1) * (vf(q) if 'vat' in way and C[q]['kind'] == 'rsv' else 1)
    q = [qs(h)[i] for i in use]; return a * mean(1 + C[i]['other'] / 100 for i in q) + (o + l) * mean(f(i) for i in q)
halves = [h for h in rev if h >= '2013-09']; cnt = [h for h in halves if not '2020' <= h[:4] <= '2023']; assert len(halves) == 27 and len(cnt) == 19
cut = {h: rev[h]['day'] - dt.timedelta(5) for h in halves}; day = {h: G[qs(h)[1]]['notice'] for h in halves}; V = {h: rev[h]['value'] for h in rev}
assert all(C[q]['notice'] <= cut[h] for h in halves for q in qs(h)); print('Chow Tai Fook in print 5 days before results in all 27 halves; closest:', min((cut[h] - C[qs(h)[1]]['notice']).days for h in halves), 'days to spare')
late = {h: (C[qs(h)[1]]['notice'] - day[h]).days for h in cnt if C[qs(h)[1]]['notice'] > day[h]}; print('counted halves where it came after our forecast day, in days:', late)
co = {}
for r in sorted(rd(H / 'company_numbers.csv'), key=lambda r: r['printed']):
    h = r['half']
    if dt.date.fromisoformat(r['printed']) <= cut[h]: k = 1 + (float(r['low']) + float(r['high'])) / 200; co[h] = (V[bk(h, 2)] * k if r['scope'] == 'half' or not year(h) else (V[bk(h, 2)] + V[bk(h, 3)]) * k - V[bk(h)], r['scope'])
F = {'main': {h: ours(h) for h in halves}}; S = {'peer': {h: peer(h) for h in halves}}
for tag, e in (('', 0), ('_gold', 1), ('_halfgold', .5)):
    for nm, fn in {'last': lambda a: a(1), 'yearago': lambda a: a(2), 'mix': lambda a: (a(1) + a(2)) / 2, 'growth': lambda a: a(2) * a(1) / a(3), 'season2': lambda a: a(1) * (a(2) / a(3) + a(4) / a(5)) / 2, 'avg2y': lambda a: (a(2) + a(4)) / 2,
                   'avg3': lambda a: mean(map(a, (1, 2, 3))), 'avg4': lambda a: mean(map(a, (1, 2, 3, 4))), 'avg6': lambda a: mean(map(a, range(1, 7)))}.items():
        S[nm + tag] = {h: fn(lambda k: V[bk(h, k)] * (gp(h) / gp(bk(h, k))) ** e) for h in halves}
for nm, k in {'two': dict(drop='two'), 'noshops': dict(drop='shops'), 'sss': dict(drop='rev'), 'ownlic': dict(drop='lic'), 'q1': dict(use=(0,)), 'q2': dict(use=(1,))}.items(): F[nm] = {h: ours(h, **k) for h in halves}
ms = lambda f, h: abs(f[h] / V[h] - 1) * 100; av = lambda f, k=cnt: mean(ms(f, h) for h in k); withco = lambda s, only=None: {h: co[h][0] if h in co and only in (None, co[h][1]) else s[h] for h in halves}
def word(w, n, l8, a, b): return 'worth building' if w >= .7 * n and l8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w >= n / 2 else 'skip'
def show(name, f, s, k=cnt, quiet=False):
    w = [h for h in k if ms(f, h) < ms(s, h)]; l8 = sum(h in w for h in k[-8:]); a, b = av(f, k), av(s, k); g = word(len(w), len(k), l8, a, b)
    if g == 'worth building' and {word(len(w) - 1, len(k), l8 - 1, a, b), word(len(w) - 1, len(k), l8, a, b)} != {g}: g = 'build with caution (a pass that one flipped win ends)'
    if not quiet: print(f'{name:74} {len(w):2}/{len(k):<2} last 8 {l8}  {a:5.2f} v {b:5.2f} ({1 - a / b:+.0%})  {g if len(k) >= 12 else "too few to judge"}')
    return w, l8, a, b, g
rank = sorted((av(s), n) for n, s in S.items()); print('rivals by average miss:', [(n, round(a, 2)) for a, n in rank[:6]], '... of', len(rank)); hard = S[rank[0][1]]
show('tally 1: main v hardest frozen rival (Chow Tai Fook)', F['main'], hard); A = withco(hard); won = show('TALLY 2, THE VERDICT: the same, company number where printed', F['main'], A)[0]
B = sorted((av(F[k]), k) for k in F if k != 'main'); print('shorter forms:', [(k, round(a, 2)) for a, k in B]); show(f'grade B: main v {B[0][1]}', F['main'], F[B[0][1]])
old = {r['half']: r for r in rd(H / 'data/periods.csv')}; print('largest difference from the tester, HK$ m: main', round(max(abs(F['main'][h] - float(old[h]['main'])) for h in halves), 2), '| all frozen rivals', round(max(abs(s[h] - float(old[h][n])) for n, s in S.items() for h in halves), 2))

print('\n== 3. Rivals from review_candidates.md (company number put in, as in tally 2)'); P = S['peer']; d = lambda h, p=1: P[h] * (V[bk(h)] / peer(bk(h))) ** p if h > '2013-09' else None
cr = {r['half']: r for r in rd(CT / 'revenue.csv')}; ctfday = {h: dt.date.fromisoformat(cr[h]['release_date']) for h in halves}
def actual(h):
    b = bk(h, 2)
    if ctfday[h] > cut[h] or b not in cr: return P[h]
    a, o, l = part(h); g = lambda c: float(cr[h][c]) / float(cr[b][c]); return a * g('other') + (o + l) * g('mainland')
sub = cnt[1:]; N = {'1 yuan growth in HK$': {h: peer(h, 'fx') for h in halves}, '2 with currency and VAT': {h: peer(h, 'fx vat') for h in halves}, '3 latest quarter only': {h: peer(h, use=(1,)) for h in halves},
    '4 x last error': {h: d(h) or P[h] for h in halves}, '5 x root of last error': {h: d(h, .5) or P[h] for h in halves}, '6 its real revenue growth where out': {h: actual(h) for h in halves}, '7 half it, half "mix"': {h: (P[h] + S['mix'][h]) / 2 for h in halves},
    '8 year ago x half of latest growth': {h: V[bk(h, 2)] * (1 + V[bk(h)] / V[bk(h, 3)]) / 2 for h in halves}, '10 mixture of 1 and 4': {h: (peer(h, 'fx') + (d(h) or P[h])) / 2 for h in halves}}
for k, s in N.items(): show(k + f' (alone {av(s):.2f}, {len(show("", F["main"], s, quiet=True)[0])} won)', F['main'], withco(s))
show('9 frozen rival, company number only where it is for the half itself', F['main'], withco(P, 'half')); print('its results were out by the cut-off in', sum(ctfday[h] <= cut[h] for h in cnt), 'of 19 counted halves')
print('-- other readings, information only, cannot raise the verdict'); show('A. no Chow Tai Fook: v half last half, half a year ago', F['main'], S['mix']); show('A. the same with company numbers', F['main'], withco(S['mix']))
B1 = {h: P[h] if h not in late and C[qs(h)[1]]['notice'] <= day[h] else peer(h, use=(0,)) for h in halves}; show('B. Chow Tai Fook as in print on our day (else its first quarter alone)', F['main'], B1); show('B. the same with company numbers', F['main'], withco(B1))
B2 = {h: P[h] if C[qs(h)[1]]['notice'] <= day[h] else S['mix'][h] for h in halves}; show('B. as the tester had it (else half last, half a year ago), company numbers', F['main'], withco(B2))
cn = {h: co[h][0] if h in co and h != '2025-09' else B1[h] for h in halves}; show('B. and company numbers only if in print on our day', F['main'], cn)
print('-- C. mirror test: Chow Tai Fook revenue from Luk Fook growth, its 16 counted halves')
c16 = [h for h in halves if h >= '2014-09' and not '2020-03' <= h <= '2024-03']; cv = {h: float(cr[h]['value']) for h in halves}
def cm(h): b = cr[bk(h, 2)]; g = [rates(q) for q in qs(h)]; r = part(h); w = r[1] / (r[1] + r[2]); return float(b['other']) * mean(x[0] for x in g) + float(b['mainland']) * mean(w * x[1] + (1 - w) * x[2] for x in g)
cp = {r['half']: r for r in rd(CT / 'periods.csv')}; e1 = [abs(cm(h) / cv[h] - 1) * 100 for h in c16]; key = 'form' if 'form' in cp[c16[0]] else 'main'; print('columns:', key); e2 = [abs(float(cp[h][key]) / cv[h] - 1) * 100 for h in c16]
print(f'its own form misses by {mean(e2):.2f}, Luk Fook\'s growth by {mean(e1):.2f}; its own form nearer in {sum(a < b for a, b in zip(e2, e1))} of 16')

print('\n== 4. Robustness, tally 2'); m = F['main']
for t, k in {'without September 2019': [h for h in cnt if h != '2019-09'], 'without September 2025': [h for h in cnt if h != '2025-09'], 'before 2020 alone': [h for h in cnt if h < '2020'], 'since 2024 alone': [h for h in cnt if h > '2024'],
             'without Sept 2018 and Sept 2026 (direction in the idea note)': [h for h in cnt if h not in ('2018-09', '2026-09')], 'without Sept 2025 and March 2014 to 2025 (memory)': [h for h in cnt if h != '2025-09' and not (year(h) and h < '2026')], 'all 27': halves}.items(): show(t, m, A, k); show('   the same, tally 1', m, hard, k)
g = {h: ms(m, h) - ms(A, h) for h in cnt}; print('wins:', won); print('our miss less the rival\'s, points:', {h: round(v, 1) for h, v in sorted(g.items(), key=lambda t: t[1])})
w0, l0, a0, b0, _ = show('', m, A, quiet=True)
for k in (1, -1): print(f'one win {"more" if k > 0 else "fewer"}, misses unchanged: {len(w0) + k}/19 -> {word(len(w0) + k, 19, l0 + k, a0, b0)}')
dr = {h: show('', m, A, [x for x in cnt if x != h], True) for h in cnt}; print('leaving out one half:', {w: [h for h in cnt if dr[h][4] == w] for w in {v[4] for v in dr.values()}})
print('the least we could miss by in March 2016 and win: the gap is', round(g['2016-03'], 2), 'points; March 2026:', round(g['2026-03'], 2)); c9 = withco(P, 'half')
print('mean gain, points:', round(-mean(g.values()), 2), 'standard error', round((sum((v - mean(g.values())) ** 2 for v in g.values()) / 18 / 19) ** .5, 2))
print('\n== 5. Added after the first run of this file, information only')
B3 = {h: peer(h, 'fx') if C[qs(h)[1]]['notice'] <= day[h] else peer(h, 'fx', (0,)) for h in halves}
show('Chow Tai Fook as in print on our day, yuan turned into HK$', F['main'], B3); show('   the same with company numbers', F['main'], withco(B3))
show('1 yuan growth in HK$, company number only where for the half itself', F['main'], withco(N['1 yuan growth in HK$'], 'half'))
show('1 yuan growth in HK$, without September 2019', F['main'], withco(N['1 yuan growth in HK$']), [h for h in cnt if h != '2019-09'])
x = dict(G['2019Q3']); G['2019Q3'] |= dict(shops_ml=136., shops_lic=1745.); print('September 2019 with Luk Fook-brand shops only, like the year before (the table counts all brands): miss', round(ms({'2019-09': ours('2019-09')}, '2019-09'), 1), 'instead of', round(ms(m, '2019-09'), 1)); G['2019Q3'] = x
