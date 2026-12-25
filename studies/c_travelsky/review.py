"""Independent review of the TravelSky test. Own code: re-reads the saved HKEXnews PDFs with another PDF reader (pypdfium2) and never imports score.py or make_tables.py.
The study's tables are only compared with, at the end of part 1.   review.py > out_review.txt"""
import csv, json, pathlib, re, sys
import numpy as np, pandas as pd, pypdfium2 as pdfium
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; D = H / 'data'; K = D / 'review_text'; K.mkdir(exist_ok=True); num = lambda s: int(s.replace(',', ''))
def text(f):                                                                    # pages joined by a form feed; cached (data/ is not committed)
    o = K / (f.stem + '.txt')
    if not o.exists(): d = pdfium.PdfDocument(str(f)); o.write_text('\f'.join(p.get_textpage().get_text_range() for p in d), encoding='utf-8')
    return o.read_text(encoding='utf-8')
flat = lambda t: re.sub(r'\s+', ' ', t)
# ---------------------------------------------------------------- 1. figures from the papers
REV, CNT, DATE, PRIOR = {}, {}, {}, {}
for f in sorted((D / 'results').glob('*.pdf')):
    if f.name.startswith('20230411'): continue                                   # revised copy of the 2022 paper: the first print (23 March 2023) is used
    d = pd.Timestamp(f.name[:8]); t = flat(text(f)); y, k = (d.year, 'H1') if d.month >= 7 else (d.year - 1, 'FY'); p = f'{y}{k}'; DATE[p] = d
    g = lambda rx: next(((num(a), num(b)) for a, b in re.findall(rx + r'[^0-9]{0,40}?((?:\d{1,3},)+\d{3}) ((?:\d{1,3},)+\d{3})(?![,\d])', t, re.I)), None)
    a = g('aviation information technology services?(?: revenue)?'); q = g(r'aviation information platform services revenue ?[（(]? ?Note 1 ?[)）]?'); s, l = g('data service (?:income|revenue)'), g('logistics business income')
    REV[p] = dict(ait=a[0] if a else None, data=s[0] if s else None, logi=l[0] if l else None, plat=q[0] if q else None); PRIOR[p] = (a or q or (None, None))[1]
    m = next((x for x in re.finditer(r'approximately (\d{3}\.\d) ?million((?:(?!million).){0,200}?(?:increase|decrease|growth) of (?:approximately|about) )(\d+(?:\.\d+)?) ?%', t) if re.search('distribution|ETD', t[max(0, x.start() - 330):x.end()])), None)
    CNT[p] = (float(m[1]), (-1 if re.search('decrease', m[2]) else 1) * float(m[3])) if m else (None, None)
r0 = PRIOR['2009H1']; REV['2008H1'] = dict(ait=r0, data=None, logi=None, plat=None); DATE['2008H1'] = DATE['2009H1']
R = pd.read_csv(H / 'revenue.csv').set_index('period'); C = pd.read_csv(H / 'counts.csv').set_index('period'); bad = []
for p in R.index:
    for a, b in (('ait', 'ait'), ('data', 'data_service'), ('logi', 'logistics'), ('plat', 'platform')):
        x, z = REV[p][a], R.loc[p, b]
        if (x is None) != pd.isna(z) or (x is not None and x != z): bad.append((p, b, x, z))
    if str(DATE[p].date()) != R.release_date[p]: bad.append((p, 'date', str(DATE[p].date()), R.release_date[p]))
for p in C.index:
    if CNT[p] != (C.million[p], C.growth[p]): bad.append((p, 'count', CNT[p], (C.million[p], C.growth[p])))
print(f'1. Re-read with another PDF reader: {len(R)} revenue periods (AIT, data, logistics, platform, date) and {len(C)} booking counts with growth.\n   differences from revenue.csv and counts.csv:', bad or 'none')
res = [(p, PRIOR[p], REV[f'{int(p[:4]) - 1}{p[4:]}']['ait']) for p in PRIOR if f'{int(p[:4]) - 1}{p[4:]}' in REV and REV[p]['ait'] and PRIOR[p] != REV[f'{int(p[:4]) - 1}{p[4:]}']['ait']]
print('   year-ago revenue restated in the next paper:', res or 'never'); dg = {p: round((CNT[p][0] / CNT[q][0] - 1) * 100 - CNT[p][1], 2) for p in CNT for q in [f'{int(p[:4]) - 1}{p[4:]}'] if q in CNT}
print('   growth from first-printed levels less printed growth, points: largest', sorted(dg.items(), key=lambda x: -abs(x[1]))[:4])

# ---------------------------------------------------------------- 2. forecasts, own formulas
def shift(h, n): k = 2 * int(h[:4]) + int(h[5]) - 1 - n; return f'{k // 2}H{k % 2 + 1}'
def lev(tab, h):                                                                # half-year level; second half = year less first half
    if h[5] == '1': return tab.get(h)
    a, b = tab.get(h[:4] + 'FY'), tab.get(h[:4] + 'H1'); return None if a is None or b is None else a - b
OLD = {p: v['ait'] for p, v in REV.items() if v['ait']}; WIDE = {p: v['plat'] or (v['ait'] + v['data'] + v['logi'] if v['data'] else None) for p, v in REV.items()}
NEWDEF = ('2025H2', '2026H1'); FZ = json.load(open(H / 'frozen_choices.json', encoding='utf-8')); cnt = {p: v[0] for p, v in CNT.items()}
def growth(h, c=cnt):
    b = {}                                                                      # year-ago count, or this year's / (1 + printed growth) where the two differ by more than 0.5 points
    for p in ([h] if h[5] == '1' else [h[:4] + 'H1', h[:4] + 'FY']):
        q = f'{int(p[:4]) - 1}{p[4:]}'; gp = CNT[p][1]; b[p] = c[q] if q in c and abs((CNT[p][0] / CNT[q][0] - 1) * 100 - gp) <= .5 else c[p] / (1 + gp / 100)
    return lev(c, h) / (b[h] if h[5] == '1' else b[h[:4] + 'FY'] - b[h[:4] + 'H1'])
def make(c=cnt):
    out, h = [], '2010H1'
    while h != '2026H2':
        # the new line is used for 2026H1 throughout; for 2025H2 the wide sum of the old lines is the base (study's own choice, not counted)
        v = lambda n: lev(WIDE if h in NEWDEF else OLD, shift(h, n)) or lev(WIDE, shift(h, n)) or np.nan
        act, l1, y1, l3, y2 = (v(n) / 1000 for n in (0, 1, 2, 3, 4)); g = growth(h, c); fee = (l1 / l3) / growth(shift(h, 1), c)
        out.append(dict(half=h, actual=act, count_growth=(g - 1) * 100, form=y1 * g, half_fee=y1 * g * fee ** .5, full_fee=y1 * g * fee, last_half=l1, year_ago=y1, latest_growth=y1 * l1 / l3, same_half_growth=y1 * y1 / y2, avg_two_years=(y1 + y2) / 2)); h = shift(h, -1)
    return pd.DataFrame(out).set_index('half')
P = make(); O = pd.read_csv(H / 'periods.csv').set_index('half'); names = dict(form='form', half_fee='F_half', full_fee='F_drift', last_half='S_last', year_ago='S_yearago', latest_growth='S_growth', same_half_growth='S_growth_same', avg_two_years='S_avg2y', actual='actual')
E = P[list(names)[:-1]].div(P.actual, axis=0) - 1; M = E.abs() * 100; dif = {a: float((P[a] / O[b] - 1).abs().max() * 100) for a, b in names.items()}
print('\n2. Largest difference from the study\'s periods.csv over 33 halves, % of the value:', {k: round(v, 4) for k, v in dif.items()})
cntd = [h for h in P.index if h in FZ['counted']]; RIV = ['last_half', 'latest_growth', 'year_ago', 'avg_two_years', 'same_half_growth']; allh = pd.Index(cntd)
def rec(s, K, f='form', T=None): T = M[s] if T is None else T; a, b = M.loc[K, f], T.loc[K]; return int((a < b).sum()), len(K), a.mean(), b.mean(), a.median(), b.median()
def lab(r, last=None):
    w, n, a, b = r[:4]; return 'too few' if n < 12 else ('over 70% won' if w / n >= .7 and a < b else 'caution' if a <= .9 * b and w / n >= .5 else 'skip')
fmt = lambda r: f'{r[0]:2}/{r[1]:<2} mean {r[2]:5.2f} v {r[3]:6.2f} ({(r[2] / r[3] - 1) * 100:+4.0f}%)  middle {r[4]:5.2f} v {r[5]:5.2f} ({(r[4] / r[5] - 1) * 100:+4.0f}%)  {lab(r)}'
print('   counted halves:', len(cntd), '| the frozen rule picks:', min(RIV, key=lambda s: M.loc[cntd, s].mean()), '| last 8:', cntd[-8:])
# ---------------------------------------------------------------- 3. which rival is hardest
views = {'all 22 counted': cntd, 'without 2024H1': [h for h in cntd if h != '2024H1'], 'without 2024H1 and 2024H2': [h for h in cntd if h[:4] != '2024'], '2010 to 2019': [h for h in cntd if h < '2020'], '2015 to 2019': [h for h in cntd if '2015' <= h < '2020'], 'last 8 counted': cntd[-8:], '2024 on': [h for h in cntd if h > '2024'], '2024H2 on': [h for h in cntd if h > '2024H1']}
print('\n3. Main form against every simple forecast ("skip", "caution" and "over 70% won" by the written bars; "too few" under 12 halves)')
for n, V in views.items():
    print(f'   {n}: smallest average miss = {min(RIV, key=lambda s: M.loc[V, s].mean())}, smallest middle miss = {min(RIV, key=lambda s: M.loc[V, s].median())}')
    for s in RIV: print(f'      {s:17}', fmt(rec(s, V)))
pan = lambda h: '2020' <= h < '2024'; dist = [h for h in P.index if pan(shift(h, 1)) or pan(shift(h, 3))]
alt = {'year ago unchanged instead': M.latest_growth.where(~P.index.isin(dist), M.year_ago), 'last half unchanged instead': M.latest_growth.where(~P.index.isin(dist), M.last_half)}
und = [h for h in cntd if h not in dist]; print('   Protocol rule "build simple forecasts from undistorted periods only": the latest growth rests on a 2020-23 half in', [h for h in cntd if h in dist])
print('      those halves left out      ', fmt(rec('latest_growth', und)))
for n, T in alt.items():
    for v in ('all 22 counted', 'last 8 counted'): print(f'      {n:28} {v:15}', fmt(rec(None, views[v], T=T)))
best = M.loc[:, ['last_half', 'latest_growth', 'year_ago']].min(axis=1); rng = np.random.default_rng(1)
for n, V in (('all 22', cntd), ('without 2024H1', views['without 2024H1'])):
    a, b = M.loc[V, 'form'].values, M.loc[V, 'latest_growth'].values; I = rng.integers(0, len(V), (20000, len(V))); q = a[I].mean(1) / b[I].mean(1); w = (a < b)[I].mean(1)
    print(f'   redrawing the halves 20,000 times, against latest growth, {n}: at least 10% smaller and half won in {((q <= .9) & (w >= .5)).mean():.0%}; no smaller at all in {(q >= 1).mean():.0%}; middle 90% of the ratio {np.quantile(q, .05):.2f} to {np.quantile(q, .95):.2f}')
print('   against last half, one half left out: ratio', *(f'{x:.2f}' for x in (lambda z: (min(z), max(z)))([M.loc[V, 'form'].mean() / M.loc[V, 'last_half'].mean() for V in ([k for k in cntd if k != h] for h in cntd)])))
# ---------------------------------------------------------------- 4. was the same number in print?
N = list(csv.DictReader(open(H / 'notice_dates.csv', encoding='utf-8'))); early = {}
for f in sorted((D / 'notices').glob('*.pdf')):
    t = flat(text(f)); m = re.search(r'KEY OPERATING DATA AS OF (JUNE|DECEMBER) (\d{4})', t)
    if m:
        tot = [(num(a), num(b)) for a, b in re.findall(r'Total ((?:\d{1,3},)+\d{3}) ((?:\d{1,3},)+\d{3})', t)][:2]; assert len(tot) == 2; early[m[2] + ('H1' if m[1] == 'JUNE' else 'FY')] = (pd.Timestamp(f.name[:8]), sum(x[0] for x in tot) / 1e6, sum(x[1] for x in tot) / 1e6)
print('\n4. June or December counts printed early on HKEXnews:', {p: (str(d.date()), round(a, 2), 'later paper', cnt[p]) for p, (d, a, b) in early.items()})
assert all(round(a, 1) == cnt[p] and d < DATE[p] for p, (d, a, b) in early.items()); solid = [h for h in P.index if (h if h[5] == '1' else h[:4] + 'FY') in early]
print('   halves with solid proof that the same number was public before the results:', solid, '| of these counted:', [h for h in solid if h in cntd] or 'none')
for s in RIV: print(f'      solid halves, against {s:17}', fmt(rec(s, solid)))
cls = {}
for h in cntd:
    mo, y = ('JUN' if h[5] == '1' else 'DEC'), h[:4]; r = next(x for x in N if re.search(rf'-\s*{mo}[A-Z]*\.?\s*{y}', x['title'], re.I)); st = pd.Timestamp(re.search(r'com/(20\d{6})', r['link_not_opened'])[1]); d = pd.Timestamp(r['date']); rd = DATE[h if h[5] == '1' else y + 'FY']
    cls[h] = 'A list date and file stamp agree' if abs((st - d).days) <= 2 else 'B list date impossible, file stamp before the results' if st < rd else 'C file stamped January 2015, long after the results: list date only' if (d.month, d.day) != (12, 31) else 'D file stamped January 2015 and list date impossible: next notice\'s date only'
print('   the 22 counted halves by what shows a paper existed in time (the number itself is not shown for any of them)')
for c in sorted(set(cls.values())):
    V = [h for h in cntd if cls[h] == c]; print(f'      {c}: {len(V)} {V}')
    for s in ('last_half', 'latest_growth', 'year_ago'): print(f'         {s:14}', fmt(rec(s, V)))
AB = [h for h in cntd if cls[h][0] in 'AB']; print('      A and B together:', len(AB)); [print(f'         {s:14}', fmt(rec(s, AB))) for s in ('last_half', 'latest_growth', 'year_ago')]
for n, V in (('A and B without 2024H1', [h for h in AB if h != '2024H1']), ('A and B without 2024H1 and 2024H2', [h for h in AB if h[:4] != '2024']), ('A and B without the three halves whose growth rival rests on 2020-23', [h for h in AB if h not in dist]), ('A and B, 2014H2 to 2019H2', [h for h in AB if h < '2020'])): print(f'      {n}, against latest_growth', fmt(rec('latest_growth', V)))
for e in (-.02, -.01, .01, .02):
    X = P.actual * 0 + np.nan
    for h in cntd: X[h] = P.form[h] * (1 + e)                                    # this half's early count off by e, year-ago count right
    m = ((X / P.actual - 1).abs() * 100)[cntd]; print(f'   if every early count had been {e:+.0%} off: against last half {int((m < M.last_half[cntd]).sum())}/22, miss {m.mean():.2f} v {M.last_half[cntd].mean():.2f}; against latest growth {int((m < M.latest_growth[cntd]).sum())}/22')
# ---------------------------------------------------------------- 5. since 2024
print('\n5. Since 2024, error in % (2025H2 is not counted)'); Z = E.loc['2024H1':, ['form', 'half_fee', 'year_ago', 'latest_growth', 'last_half']] * 100; Z.insert(0, 'revenue_growth', (P.actual / P.year_ago - 1) * 100); Z.insert(0, 'count_growth', P.count_growth); print(Z.round(2).to_string())
for n, V in (('counted since 2024', views['2024 on']), ('counted since 2024H2', views['2024H2 on']), ('all since 2024H2, 2025H2 in', ['2024H2', '2025H1', '2025H2', '2026H1'])):
    for s in ('year_ago', 'last_half', 'latest_growth'): print(f'   {n:28} against {s:14}', fmt(rec(s, V)))
print('   forecast above the figure: 2010-2019', int((E.form[views['2010 to 2019']] > 0).sum()), 'of 18; since 2024', int((Z.form > 0).sum()), 'of 5')
rv = lambda y: (REV[y + 'FY']['ait'] or np.nan) / cnt[y + 'FY'] / 1000; print('   revenue per booking, RMB:', {y: round(rv(y), 2) for y in ('2009', '2014', '2019', '2023', '2024')})
ex = [h for h in P.index if h in cntd or h in ('2010H2', '2014H1', '2025H2')]
print('\n6. Were the frozen choices tuned? With the three halves left out for other reasons than 2020-23 put back:'); [print(f'   {s:14}', fmt(rec(s, ex))) for s in ('last_half', 'latest_growth', 'year_ago')]
y = '2014'; raw = P.year_ago['2014H2'] * lev(cnt, '2014H2') / lev(cnt, '2013H2'); print(f'   the 0.5 point rule changes only 2014H2: error {E.form["2014H2"] * 100:.2f}% with it, {(raw / P.actual["2014H2"] - 1) * 100:.2f}% without; won either way: {abs(raw / P.actual["2014H2"] - 1) * 100 < M.last_half["2014H2"]}')
