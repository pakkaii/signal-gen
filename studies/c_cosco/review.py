"""Independent review of this study. Own reading of the saved PDFs (pypdfium2; the study used pdfplumber) and own scoring; score.py, make_revenue.py and read_ooil.py are not used.   review.py > out_review.txt
Reads data/ (local). Writes nothing."""
import csv, datetime as dt, io, json, html, pathlib, re, statistics as st, sys, zipfile
import pypdfium2
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent
n = lambda s: [float(x.replace(',', '')) for x in re.findall(r'(?<![\d,.])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d,])', s)]
def text(f): return [p.get_textpage().get_text_range().replace('\r', '') for p in pypdfium2.PdfDocument(f)]
def q_add(q, k): i = int(q[:4]) * 4 + int(q[5]) - 1 + k; return f'{i // 4}Q{i % 4 + 1}'
# dates and times straight from HKEXnews's own title lists
when = {}
for w in ('ooil', 'parent'):
    for x in json.loads(json.load(open(H / f'data/list_{w}.json', encoding='utf-8'))['result']): when[x['FILE_LINK'].rsplit('/', 1)[1]] = dt.datetime.strptime(x['DATE_TIME'], '%d/%m/%Y %H:%M')
def meta(f): return when[f.name.split('_', 1)[1]]
# 1. OOCL liner revenue: the text gives US$ million to one decimal; the table must hold exactly one total in thousands that rounds to it, with four lanes adding up to it
O = {}
for f in sorted((H / 'data/ooil').glob('*.pdf')):
    t = '\n'.join(text(f)); s = re.sub(r'\s+', ' ', t)
    if re.search('CLARIFICATION', s): continue
    m = re.search(r'(first|second|third|fourth) quarter ended \d+\w* (?:March|June|September|December),? (20\d\d)', s, re.I); q = f"{m[2]}Q{['first', 'second', 'third', 'fourth'].index(m[1].lower()) + 1}"
    say = float(re.search(r'US\s*Dollars?\s*([\d,]+\.\d)\s*million', s)[1].replace(',', '')); g = re.search(r'revenue\s+(increased|decreased|rose|fell|was)[^%]*?([\d.]+)%', s, re.I)
    c = {x for x in n(t) if abs(x / 1e3 - say) < .0501}; v = [x for x in n(t) if x == int(x)]
    lanes = any(abs(sum(v[i:i + 4]) - x) <= 3 for x in c for i in range(len(v) - 3)) or any(abs(sum(v[i:i + 8:2]) - x) <= 3 or abs(sum(v[i:i + 16:4]) - x) <= 3 for x in c for i in range(len(v)))
    assert len(c) == 1, (q, say, c); O[q] = dict(v=c.pop() / 1e3, t=meta(f), lanes=lanes, growth=(g[1], g[2]) if g else None)
# 2. Parent: quarterly reports (Chinese rules), results announcements (Hong Kong rules), preliminary results
Q, N9, HY, FY, SH = {}, {}, {}, {}, []
for f in sorted((H / 'data/quarterly').glob('*.pdf')):
    P = text(f); y = int(f.name[:4]); L = [n(l) for p in P for l in p.split('\n') if re.match(r'\W*(1\. ?Total|Operating revenue)', l, re.I) and re.search('revenue', l, re.I)]; L = [[x for x in l if x > 1e9] for l in L]; L = [l for l in L if l]
    if not L: continue
    if int(f.name[4:6]) < 7: Q[f'{y}Q1'] = (L[0][0] / 1e6, meta(f)); continue
    full = next((l for l in L if len(l) == 4 and l[2] > l[0]), None); key = L[0]
    if full: q3, m9 = full[0], full[2]
    else: q3 = key[0]; m9 = next(x for l in L[1:] for x in l[:1])
    Q[f'{y}Q3'] = (q3 / 1e6, meta(f)); N9[y] = m9 / 1e6
for f in sorted((H / 'data/results').glob('*.pdf')):
    s = '\n'.join(text(f)); y = int(f.name[:4]); full = int(f.name[4:6]) < 7
    i = re.search(r'\(?from\s+external\s*customers\s*\)?', s, re.I); v = n(s[i.end():i.end() + 260].replace('—', ' '))
    tot = n(re.search(r'\n\W*Revenues?\s+(?:\d+ )?(\d[\d,]+ \d[\d,]+)', s)[1])[0]; cont = v[0]
    seg = s[i.end():i.end() + 260].split('\n'); k = v.index(tot); extra = [x for x in v[k + 1:k + 5] if x > 2e5 and x < 1.3 * tot]; note = 0
    big = [x for x in extra if x > tot]                                                        # group total incl. units being sold (2018 to 2020)
    if big: note = big[0] - tot
    elif y in (2013, 2014, 2016, 2017) and re.search(r'discontinued operations?', s[max(0, i.start() - 2500):i.start()], re.I):
        d = re.search(r'Total revenues?\s+[\d,]+ [^\n]*? ' + re.escape(f'{int(tot):,}') + r'([^\n]*)', s); w = n(d[1]) if d else []; note = w[-1] if w else 0
    (FY if full else HY)[y - 1 if full else y] = ((tot + note) / 1e3, meta(f), note / 1e3); SH.append((meta(f), cont, tot))
for f in sorted((H / 'data/alerts').glob('*.pdf')):
    s = '\n'.join(text(f)); m = re.search(r'Operating revenue ([\d,.]+) ([\d,.]+)', s)
    if m: v = float(m[1].replace(',', '')); v *= 100 if v < 5e4 else 1; FY[int(f.name[:4]) - 1] = (v, meta(f), 0.)        # RMB 100 million in 2022, million in 2021
R = dict(Q)
for y in HY: R.setdefault(f'{y}Q2', (HY[y][0] - Q[f'{y}Q1'][0], HY[y][1])) if f'{y}Q1' in Q else None
for y in FY:
    if y in N9: R[f'{y}Q4'] = (FY[y][0] - N9[y], FY[y][1])
S = {r['period']: r for r in csv.DictReader(open(H / 'revenue.csv', encoding='utf-8'))}; So = {r['quarter']: r for r in csv.DictReader(open(H / 'ooil_quarters.csv'))}
print('A. FIGURES RE-READ FROM THE PDFs')
print('parent quarters', len(R), '; missing from mine:', sorted(set(S) - set(R)), '; value differs by more than 0.02m:', [(q, round(R[q][0], 2), S[q]['value']) for q in sorted(R) if q in S and abs(R[q][0] - float(S[q]['value'])) > .02], '; date or time differs:', [q for q in R if q in S and R[q][1].strftime('%Y-%m-%d %H:%M') != S[q]['release_date'] + ' ' + S[q]['time_hk']])
print('OOCL quarters', len(O), '; value differs:', [q for q in O if abs(O[q]['v'] * 1e3 - float(So[q]['rev'])) > .5], '; date or time differs:', [q for q in O if O[q]['t'].strftime('%Y-%m-%d %H:%M') != So[q]['date'] + ' ' + So[q]['time_hk']], '; lanes not confirmed by my reading:', [q for q in O if not O[q]['lanes']])
s2 = [(r['public'], float(r['container']), float(r['total'])) for r in csv.DictReader(open(H / 'shares.csv', encoding='utf-8'))]
print('shares a', len(SH), '; differ:', [a for a, b in zip(sorted(SH), s2) if (a[0].strftime('%Y-%m-%d'), a[1], a[2]) != b])
print('sales of units being sold added back (RMB m):', {k: round(v[2], 1) for d in (HY, FY) for k, v in d.items() if v[2]})
print('Hong Kong half-year against Chinese nine months less third quarter, %:', {y: round((HY[y][0] / (N9[y] - Q[f'{y}Q3'][0]) - 1) * 100, 2) for y in HY if y in N9})
# 3. forecasts
z = csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(next((H / 'data').glob('eurofxref-hist*.zip'))).open('eurofxref-hist.csv'), 'utf-8')); fx = {}
for r in z:
    if r['CNY'] not in ('N/A', '') and r['Date'] >= '2013': fx.setdefault(f"{r['Date'][:4]}Q{(int(r['Date'][5:7]) + 2) // 3}", []).append(float(r['CNY']) / float(r['USD']))
fx = {q: st.mean(v) for q, v in fx.items()}; oc = {q: O[q]['v'] * fx[q] for q in O}
A = dict(R)
def chinese(name): s = '\n'.join(text(H / 'data/extra' / name)); return float(re.search(r'营业收入\s*([\d,.]+)', s)[1].replace(',', '')) / 1e6
for q, f in (('2013Q4', '20140328_ltn20140328053_c.pdf'), ('2014Q4', '20150326_ltn201503261247_c.pdf')): A[q] = (chinese(f) - N9[int(q[:4])], R[q][1])
A['2014Q2'] = (N9[2014] - Q['2014Q3'][0] - Q['2014Q1'][0], Q['2014Q3'][1])
qs = [q_add('2015Q1', i) for i in range(47)]; CUT, JOIN = '2016Q2', '2018Q3'; EXC = ('2016Q1', '2016Q2', '2018Q3')
def build(R, exc=EXC, perim=True):
    out = []
    for q in qs:
        if q in exc: continue
        t = O[q]['t']
        def v(k):
            if k not in R or R[k][1].date() > t.date() or (perim and q > CUT and k < CUT): return None
            return R[k][0] + (oc[k] if perim and k < JOIN <= q else 0)
        a = [b / c for d, b, c in sorted(SH) if d.date() <= t.date()][-1]; r1, r4, r5, r8 = (v(q_add(q, -i)) for i in (1, 4, 5, 8)); g = oc[q] / oc[q_add(q, -1)]
        d = dict(q=q, y=R[q][0], a=a, lead=(R[q][1].date() - t.date()).days, t0=t, t1=R[q][1], form=r1 * (a * g + 1 - a), last=r1, year=r4 or r1, growth=r4 * r1 / r5 if r4 and r5 else r1, add=r1 + oc[q] - oc[q_add(q, -1)] if q > JOIN else None, two=(r4 + r8) / 2 if r4 and r8 else None)
        r2 = v(q_add(q, -2)); d['trend'] = r1 * r1 / r2 if r2 else None; d['avg4'] = st.mean([v(q_add(q, -i)) for i in (1, 2, 3, 4)]) if all(v(q_add(q, -i)) for i in (1, 2, 3, 4)) else None
        out.append(d)
    return out
e = lambda d, k: abs(d[k] / d['y'] - 1) * 100
def rec(D, k, minlead=1): D = [d for d in D if d[k] is not None]; return f"{sum(e(d, 'form') < e(d, k) and d['lead'] >= minlead for d in D)}/{len(D)}, {st.mean(e(d, 'form') for d in D):.2f} v {st.mean(e(d, k) for d in D):.2f}" if D else '-'
yr = lambda d: int(d['q'][:4]); outs = lambda D: [d for d in D if not 2020 <= yr(d) <= 2023]
F, M = build(R), build(A)
for nm, D in (('FROZEN RULE (out_first)', F), ('AMENDED (out_amended)', M)):
    print(f'\nB. SCORE, {nm}: wins with a lead, our miss v rival miss (%)')
    V = {'counted (outside 2020-23)': outs(D), 'last 8': D[-8:], '2015-2019': [d for d in D if yr(d) < 2020], '2024 on': [d for d in D if yr(d) > 2023], '2020-23': [d for d in D if 2020 <= yr(d) <= 2023], 'all': D, 'counted, OOIL inside': [d for d in outs(D) if d['q'] > JOIN], 'counted, before OOIL joined': [d for d in outs(D) if d['q'] < JOIN], 'counted, without 2015': [d for d in outs(D) if yr(d) > 2015], 'counted, without 2015Q1': [d for d in outs(D) if d['q'] != '2015Q1'], 'counted, without half-seen 2026Q3': [d for d in outs(D) if d['q'] != '2026Q3']}
    V['counted, before the last 8'] = [d for d in outs(D) if d not in D[-8:]]
    for v, X in V.items(): print(f'  {v:34}' + ' | '.join(f'{k}: {rec(X, k)}' for k in ('last', 'year', 'growth')))
    print('  extra rivals, counted: ' + ' | '.join(f'{k}: {rec(outs(D), k)}' for k in ('two', 'avg4', 'trend', 'add')))
C = outs(M)
print('\nC. LEAD, counted quarters: notice, first print, calendar days, Hong Kong weekdays strictly between, form error %, last-quarter error %, won')
def wd(d): a, b = d['t0'].date(), d['t1'].date(); return sum((a + dt.timedelta(i)).weekday() < 5 for i in range(1, (b - a).days))
for d in C: print('  ', d['q'], d['t0'].strftime('%Y-%m-%d %H:%M'), d['t1'].strftime('%Y-%m-%d %H:%M'), d['lead'], wd(d), f"{(d['form'] / d['y'] - 1) * 100:+.2f} {(d['last'] / d['y'] - 1) * 100:+.2f}", 'won' if e(d, 'form') < e(d, 'last') and d['lead'] else 'closer, no lead' if e(d, 'form') < e(d, 'last') else 'lost')
print('  wins if a lead of at least k days is required (of 28):', {k: sum(e(d, 'form') < e(d, 'last') and d['lead'] >= k for d in C) for k in (0, 1, 2, 4, 5, 6, 7, 10, 14)})
print('  same, quarters below k days left out altogether:', {k: rec([d for d in C if d['lead'] >= k], 'last') for k in (1, 6, 7)})
print('\nD. ONE OR TWO WINS FEWER:', {w: f'{w / 28:.1%}' for w in (21, 20, 19, 18)}, '; narrowest wins (rival miss less ours, points):', sorted((round(e(d, 'last') - e(d, 'form'), 2), d['q']) for d in C if d['lead'] and e(d, 'form') < e(d, 'last'))[:6])
print('   largest shares of our total miss:', [(d['q'], f"{e(d, 'form') / sum(e(x, 'form') for x in C):.0%}") for d in sorted(C, key=lambda d: -e(d, 'form'))[:4]], '; of the rival total:', [(d['q'], f"{e(d, 'last') / sum(e(x, 'last') for x in C):.0%}") for d in sorted(C, key=lambda d: -e(d, 'last'))[:4]])
for k in (1, 2, 3): X = sorted(C, key=lambda d: e(d, 'form') - e(d, 'last'))[k:]; print(f'   without our {k} best quarter(s) against the rival: {rec(X, "last")}')
print('   medians:', round(st.median(e(d, 'form') for d in C), 2), 'v', round(st.median(e(d, 'last') for d in C), 2))
print('\nE. EXCLUDED QUARTERS PUT BACK (figures as printed; the simplest reading of the frozen bases)')
for nm, pm in (('OOCL added to older bases once OOIL is inside', True), ('no change of base at all', False)):
    X = build(A, (), pm); print(' ', nm + ':', {d['q']: f"{(d['form'] / d['y'] - 1) * 100:+.1f} v last {(d['last'] / d['y'] - 1) * 100:+.1f}, lead {d['lead']}" for d in X if d['q'] in EXC}); print('    counted', ' | '.join(f'{k}: {rec(outs(X), k)}' for k in ('last', 'year', 'growth')))
print('\nF. ADDING UP (counted, OOIL inside, 16 quarters)'); I = [d for d in C if d['add']]
print('  adding up v last quarter:', f"{sum(e(d, 'add') < e(d, 'last') and d['lead'] > 0 for d in I)}/16, {st.mean(e(d, 'add') for d in I):.2f} v {st.mean(e(d, 'last') for d in I):.2f}; form v adding up:", rec(I, 'add'))
rest = [(abs(d['form'] - d['y']) / (d['y'] - oc[d['q']]) * 100, abs(d['last'] - d['y'] - oc[q_add(d['q'], -1)] + oc[d['q']]) / (d['y'] - oc[d['q']]) * 100, d['lead']) for d in I]
print(f"  rest of the group without OOCL: {sum(a < b and l > 0 for a, b, l in rest)}/16 with a lead ({sum(a < b for a, b, l in rest)} on the miss alone), {st.mean(a for a, *_ in rest):.2f} v {st.mean(b for _, b, _ in rest):.2f}")
print('  signs of the last 8 errors:', [f"{(d['form'] / d['y'] - 1) * 100:+.1f}" for d in M[-8:]])
T = {r['quarter']: float(r['teu']) for r in csv.DictReader(open(H / 'ooil_quarters.csv'))}      # boxes: from the study's table, not re-read
for nm, k in (('only OOCL revenue per box moves (price and currency)', lambda q, p: (oc[q] / T[q]) / (oc[p] / T[p])), ('only OOCL boxes move (volume)', lambda q, p: T[q] / T[p])):
    for w, X in (('counted', C), ('counted, OOIL inside', I)):
        z = [(abs(d['last'] * (d['a'] * k(d['q'], q_add(d['q'], -1)) + 1 - d['a']) / d['y'] - 1) * 100, e(d, 'last'), d['lead']) for d in X]; print(f"  {nm}, {w}: {sum(a < b and l > 0 for a, b, l in z)}/{len(z)}, {st.mean(a for a, *_ in z):.2f} v {st.mean(b for _, b, _ in z):.2f}")
sh = [oc[d['q']] / d['y'] * 100 for d in I]; print(f'  OOCL as a share of group revenue, 16 counted: {min(sh):.1f} to {max(sh):.1f}%, average {st.mean(sh):.1f}%')
print('\nG. HOW MUCH ERROR THE PASS SURVIVES (counted, against last quarter)')
def shift(m): return sum(abs(d['form'] * (1 + m / 100) / d['y'] - 1) * 100 < e(d, 'last') and d['lead'] > 0 for d in C)
print('  every forecast moved by m%, wins of 28 (20 needed):', {m: shift(m) for m in (-3, -2, -1, -.5, .5, 1, 2, 3)})
import random; random.seed(1)
for sd in (1, 2, 3):
    w = [sum(abs(d['form'] * (1 + random.gauss(0, sd) / 100) / d['y'] - 1) * 100 < e(d, 'last') and d['lead'] > 0 for d in C) for _ in range(5000)]; print(f'  random error of {sd}% in each forecast: average wins {st.mean(w):.1f}, 20 or more in {sum(x >= 20 for x in w) / 50:.0f}% of 5000 draws')
print('\nH. ONE SET OF RULES THROUGHOUT: April-June and October-December of 2015 to 2018 as printed under Chinese rules in the Shanghai yearly reports (saved for this review in data/review/)')
B = dict(A); files = {2015: 'ANNUAL_2016-03-30_ltn201603301603_c.pdf', 2016: 'ANNUAL_2017-03-31_ltn20170331223_c.pdf', 2017: 'FY_2018-04-02_ltn20180402195_c.pdf', 2018: 'FY_2019-03-31_ltn20190331069_c.pdf'}
for y, f in files.items():
    s = '\n'.join(text(H / 'data/review' / f)); L = next(v for v in (n(l) for l in s.split('\n') if l.startswith('营业收入')) if len(v) == 4 and abs(v[0] / 1e6 - Q[f'{y}Q1'][0]) < .02)
    assert abs(L[2] / 1e6 - Q[f'{y}Q3'][0]) < .02
    for i, k in ((1, 'Q2'), (3, 'Q4')): q = f'{y}{k}'; print(f'  {q}: study {R[q][0]:.2f}, Chinese rules {L[i] / 1e6:.2f} ({(R[q][0] / (L[i] / 1e6) - 1) * 100:+.2f}%)'); B[q] = (L[i] / 1e6, R[q][1])
X = build(B); print('  counted', ' | '.join(f'{k}: {rec(outs(X), k)}' for k in ('last', 'year', 'growth'))); print('  2015-2019', rec([d for d in X if yr(d) < 2020], 'last')); X = build(B, ()); print('  with the three excluded quarters back', rec(outs(X), 'last'))
print('\nI. A PRICE RIVAL THE STUDY LEFT OUT: last quarter x growth of the China Containerized Freight Index (CCFI). Averages as printed in the parent\'s own saved papers; the index itself comes out weekly.')
# year-to-date averages printed: 2016Q1 739 (-30.2%), 2015H1 970, 2016 9M 694 (-24.4%), 2015 872, 2016H1 690.9, 2016 710.71, 2017Q1 825.3, 2018H1 796.58 (-31.37 points), 2017 820.08, second quarter of 2018 4.6% below the first
def said(name, *words): s = re.sub(r'\s+', ' ', ' '.join(text(next((H / 'data').glob(f'*/*{name}*.pdf'))))); assert all(w in s for w in words), (name, words)
said('ltn20160429003', '739', '30.2%'); said('ltn201508271204', '970 points'); said('ltn20161028998', '694 points', '24.4%'); said('ltn201603301763', '872'); said('ltn20160826003', '690.9'); said('ltn20170331311', '710.71'); said('ltn201704071402', '825.3'); said('ltn201808301577', '796.58', '31.37', '4.6%')
c15, h15, n15, y15 = 739 / .698, 970, 694 / .756, 872; h17 = 796.58 + 31.37; I1 = 2 * 796.58 / 1.954
P = {'2015Q1': c15, '2015Q2': 2 * h15 - c15, '2015Q3': 3 * n15 - 2 * h15, '2015Q4': 4 * y15 - 3 * n15, '2016Q1': 739, '2016Q2': 2 * 690.9 - 739, '2016Q3': 3 * 694 - 2 * 690.9, '2016Q4': 4 * 710.71 - 3 * 694, '2017Q1': 825.3, '2017Q2': 2 * h17 - 825.3, '2018Q1': I1, '2018Q2': I1 * .954}
D = {d['q']: d for d in C}; ks = [q for q in P if q in D and q_add(q, -1) in P]
z = []
for q in ks: d = D[q]; g = P[q] / P[q_add(q, -1)]; f = d['last'] * (d['a'] * g + 1 - d['a']); z.append((abs(f / d['y'] - 1) * 100, e(d, 'form'), e(d, 'last'), d['lead'])); print(f"  {q}: price rival {(f / d['y'] - 1) * 100:+.1f}%, ours {(d['form'] / d['y'] - 1) * 100:+.1f}%, last quarter {(d['last'] / d['y'] - 1) * 100:+.1f}%")
print(f'  {len(z)} counted quarters: ours won {sum(b < a and l > 0 for a, b, _, l in z)} (with a lead; {sum(b < a for a, b, *_ in z)} on the miss alone); average miss ours {st.mean(x[1] for x in z):.2f}, price rival {st.mean(x[0] for x in z):.2f}, last quarter {st.mean(x[2] for x in z):.2f}')
said('2025103002483', '39.49%'); said('2026042905776', '16.32%')
for q, yy in (('2025Q3', -.3949), ('2026Q1', -.1632)): d = D[q]; f = d['year'] * (1 + yy); print(f"  {q} (year ago x printed yearly index change): price rival {(f / d['y'] - 1) * 100:+.1f}%, ours {(d['form'] / d['y'] - 1) * 100:+.1f}%, last quarter {(d['last'] / d['y'] - 1) * 100:+.1f}%")
