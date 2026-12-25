"""Independent re-build, written without score.py: reads the saved papers (data/txt), not the study's tables, then compares.
review.py > out_review.txt     Prints scores and derived totals only; no terminal volumes."""
import csv, glob, os, re
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); TXT = HERE + '/data/txt/'
def lines(p): return open(p, encoding='utf-8').read().split('\n')
def halves(a, b): return [f'{y}-H{s}' for y in range(a, b + 1) for s in (1, 2)]
def prev(h, n=1):
    for _ in range(n): h = h[:4] + '-H1' if h[-1] == '2' else f'{int(h[:4]) - 1}-H2'
    return h
W = halves(2012, 2026)[:-1]

# ---------- 1. revenue: the 'company and subsidiaries' row of each results paper, first print
docs = {r['file'].split('/')[1][:-4]: r for r in csv.DictReader(open(HERE + '/documents.csv', encoding='utf-8')) if r['kind'] == 'results'}
cum, rel, link, bra = {}, {}, {}, {}
num = lambda s: 0 if s in '—–-' else int(s.replace(',', ''))
for k, r in sorted(docs.items(), key=lambda x: x[1]['date']):
    if r['date'] < '2010-08-01': continue
    y, m = int(r['date'][:4]), int(r['date'][5:7]); key = (y, 1) if m >= 8 else (y - 1, 2); L = lines(TXT + f'results_{k}.txt')
    if key not in cum:
        row = next(re.sub(r'^\D*?(?=[\d—–])', '', l).split() for l in L if re.match(r'(Company ?and ?)?(subsidiaries|Revenue) ([\d,]+|[—–]) ([\d,]+|[—–]) .*([—–]).*\d$', l) and len(l.split()) > 7)
        v = [num(x) for x in row]
        if r['date'] < '2013-08': g = (v[0] + v[1], v[2], v[3], 0, v[4])
        elif r['date'] < '2017-08': g = (v[0] + v[1], v[2], v[3], v[4], v[5])
        else: g = (v[0], v[1], v[2] + v[3], v[4], v[5])
        assert abs(sum(g[:4]) - g[4]) <= 2, (k, g); cum[key] = g; rel[f'{y if m >= 8 else y - 1}-H{key[1]}'] = r['date']
    b = next((re.match(r'Brazil ([\d,]+) ([\d,]+) ', l) for l in L if re.match(r'Brazil [\d,]+ [\d,]+ ', l)), None)
    if b: bra.setdefault(key, (num(b[1]), r['date'])); bra.setdefault((key[0] - 1, key[1]), (num(b[2]), r['date']))
rev, brazil = {}, {}
for (y, s), g in cum.items():
    rev[f'{y}-H{s}'] = g if s == 1 else tuple(a - b for a, b in zip(g, cum[y, 1]))
for (y, s), (v, d) in bra.items():
    if s == 1: brazil[f'{y}-H1'] = (v, d)
    elif (y, 1) in bra: brazil[f'{y}-H2'] = (v - bra[y, 1][0], max(d, bra[y, 1][1]))

# ---------- 2. volumes: every terminal named in the frozen file, year to date
def undouble(l):                                                       # bold lines come out with every character twice
    out = []
    for w in l.split(): out.append(w[::2] if len(w) > 1 and len(w) % 2 == 0 and w[::2] == w[1::2] else w)
    return ' '.join(out)
def kind_of(l): return 'c' if 'Container Terminal Volume' in l else 'b' if 'Bulk Cargo Volume' in l else None
def who(name, k):
    n = name.lower()
    if k == 'c':
        if n.startswith('western shenzhen'): return 'WSZ'
        if n.startswith('includ') and 'cct' in n: return 'CHIWANBOX'
        if re.match(r'(cmhi ports|cmport ?total)', n): return 'HEAD'
    elif n.startswith('cmps'): return 'SZB'
    elif n.startswith('chiwan') or n.startswith('dongguan'): return 'CHIWANBULK'
    for a, b in (('shunde', 'SHUNDE'), ('shantou', 'MAIN'), ('zhangzhou', 'MAIN'), ('daxie', 'DAXIE'), ('colombo', 'CICT'), ('hambantota', 'HIPG'), ('lom', 'LCT'), ('paran', 'TCP'), ('brazil', 'TCP'), ('jakarta', 'NPH')):
        if a in n: return b
def read(path):
    k, out = None, {}
    for l in lines(path):
        l = re.sub(r'<note [\d,]+>\s*', '', undouble(l)); k = kind_of(l) or k; m = re.match(r'(.*?[^\d,\s-]) ((?:-|[\d,]+|n/a)) ([\d,]+|-|n/a) ((?:-|[\d,]+|n/a)) ([\d,]+|-|n/a) ', l)
        if not m or not k: continue
        w = who(m[1], k)
        if w: a = out.setdefault((k, w), [0, 0]); a[0] += 0 if m[3] in ('-', 'n/a') else num(m[3]); a[1] += 0 if m[5] in ('-', 'n/a') else num(m[5])
    assert ('c', 'WSZ') in out and ('c', 'HEAD') in out, path; return out
def load(first): return {m: read(TXT + (f'first_{m}.txt' if first and os.path.exists(TXT + f'first_{m}.txt') else f'volumes_{m}.txt')) for m in [f'{y}{mm}' for y in range(2011, 2027) for mm in ('06', '12')] if os.path.exists(TXT + f'volumes_{m}.txt')}
FILES = {True: load(True), False: load(False)}
def vol(h, k, w, F, col=0):
    a = F[h[:4] + ('06' if h[-1] == '1' else '12')].get((k, w), [0, 0])[col]
    return a - (F[h[:4] + '06'].get((k, w), [0, 0])[col] if h[-1] == '2' else 0)

# ---------- 3. currencies (ECB daily, through the euro)
X = pd.read_csv(glob.glob(HERE + '/data/eurofxref*')[0]); X = X[X.Date >= '2010'].copy(); X['h'] = X.Date.str[:4] + '-H' + np.where(X.Date.str[5:7].astype(int) < 7, '1', '2')
for c in ('HKD', 'CNY', 'BRL', 'USD'): X[c] = pd.to_numeric(X[c], errors='coerce')
FX = {c: (X.HKD / (1 if c == 'EUR' else X[c])).groupby(X.h).mean() for c in ('CNY', 'BRL', 'USD', 'EUR')}

# ---------- 4. the main form, with switches
fd = {r['half']: r['first_upload'] for r in csv.DictReader(open(HERE + '/timing.csv', encoding='utf-8'))}
def forecast(h, n=1, bulk=10, first=True, step=True, fx=True, flat=False, apart=True, chiwan='frozen', joins='region'):
    F = FILES[first]; b = prev(h, n); share = chiwan if isinstance(chiwan, float) else F['201706']['c', 'CHIWANBOX'][0] / F['201706']['c', 'WSZ'][0]
    def u(p):
        c = lambda w: vol(p, 'c', w, F); t = lambda w: vol(p, 'b', w, F) / bulk
        off = 0 if p < '2018-H1' or chiwan == 'none' else 1 / 6 if p == '2018-H1' else 1
        return dict(PRD=c('WSZ') * (1 - share * off) + t('SZB') + c('SHUNDE') + t('SHUNDE') + (t('CHIWANBULK') if p < '2018-H2' else 0), YRD=c('DAXIE') * (0 if p < '2020-H2' else 1 / 3 if p == '2020-H2' else 1),
                    MAIN=c('MAIN') + t('MAIN'), CICT=c('CICT'), HIPG=c('HIPG') + t('HIPG'), LCT=c('LCT'), TCP=c('TCP'), NPH=c('NPH'))
    now, old = u(b if flat else h), u(b); R = dict(zip(('PRD', 'YRD', 'MAIN', 'OS', 'ALL'), rev[b])); e = lambda c: FX[c][h] / FX[c][b] if fx else 1
    if joins == 'skip': now = {k: v if old[k] else 0 for k, v in now.items()}                                   # a joiner is ignored in its first half
    per = R['PRD'] / old['PRD']; tot = 0
    for k in ('PRD', 'YRD', 'MAIN'): tot += e('CNY') * (R[k] * now[k] / old[k] if R[k] > 0 and old[k] else now[k] * per)
    cur = dict(CICT='USD', HIPG='USD', NPH='USD', LCT='EUR', TCP='BRL'); O = R['OS']
    if apart and b in brazil and brazil[b][1] < (fd.get(h) or rel[h]): tot += brazil[b][0] * now['TCP'] / old['TCP'] * e('BRL'); O -= brazil[b][0]; del cur['TCP']
    q = sum(old[k] for k in cur); z = sum(now[k] * e(c) for k, c in cur.items()); return tot + (O * z / q if q and O > 0 else z * per)

# ---------- 5. parent's quarters: the table is checked below against the parent's own papers
A = pd.read_csv(HERE + '/parent.csv').set_index('half')
# ---------- table
P = pd.DataFrame(index=W); P['actual'] = [rev[h][4] for h in W]; P['form'] = [forecast(h) for h in W]; P['F_yearago'] = [forecast(h, 2) for h in W]; P['F_mean'] = (P.form + P.F_yearago) / 2
r = lambda h, n: rev[prev(h, n)][4]; F0 = FILES[True]; H = lambda h, c=0: vol(h, 'c', 'HEAD', F0, c)
P['last'] = [r(h, 1) for h in W]; P['yearago'] = [r(h, 2) for h in W]; P['growth'] = [r(h, 2) * r(h, 1) / r(h, 3) for h in W]
P['head'] = [r(h, 2) * H(h) / H(h, 1) for h in W]; P['headlast'] = [r(h, 1) * H(h) / H(prev(h)) for h in W]
fxc = lambda h, n: FX['CNY'][h] / FX['CNY'][prev(h, n)]
for h in A.index:
    a = A.loc[h]; P.loc[h, 'p_yoy'] = r(h, 2) * a.quarter / a.quarter_yearago * fxc(h, 2); P.loc[h, 'p_seq'] = r(h, 1) * a.quarter * 2 / a.last_half * fxc(h, 1)
P['p_mean'] = (P.p_yoy + P.p_seq) / 2
yr = P.index.str[:4].astype(int); C = pd.Series((yr < 2020) | (yr > 2023), P.index); ok = pd.Series([bool(fd[h]) for h in W], W); S = ['last', 'yearago', 'growth', 'head', 'headlast']; PA = ['p_yoy', 'p_seq', 'p_mean']
M = lambda c: (P[c] / P.actual - 1).abs() * 100
def rec(a, b, k):
    x, y = (M(a) if isinstance(a, str) else a), M(b); k = k & x.notna() & y.notna(); g = [h for h in W if k[h]][-8:]
    return f'{int((x < y)[k].sum())}/{int(k.sum())}  {x[k].mean():.2f} v {y[k].mean():.2f}  last 8: {int((x < y)[g].sum())}/{len(g)}'
if __name__ == '__main__':
    T = pd.read_csv(HERE + '/revenue.csv').set_index('half'); bad = [(h, rev[h], tuple(T.loc[h, ['prd', 'yrd', 'main', 'overseas', 'ports']])) for h in T.index if tuple(int(x) for x in T.loc[h, ['prd', 'yrd', 'main', 'overseas', 'ports']]) != rev[h]]
    print(f'REVENUE re-read from the papers: {len(T)} halves x 5 figures, differences: {bad or "none"}'); print('release dates that differ:', [h for h in T.index if T.release_date[h] != rel[h]] or 'none')
    print('Brazil halves that differ:', [h for h in T.index if pd.notna(T.brazil[h]) and (int(T.brazil[h]), T.brazil_known[h]) != brazil.get(h)] or 'none')
    O = pd.read_csv(HERE + '/periods.csv').set_index('half'); mp = dict(form='form', F_yearago='F_yearago', F_mean='F_mean', last='S_last', yearago='S_yearago', growth='S_growth', head='S_head', headlast='S_headlast', p_yoy='S_pyoy', p_seq='S_pseq')
    print('largest difference from periods.csv, HK$ million:', {a: round(float((P[a] - O[b]).abs().max()), 2) for a, b in mp.items()})
    alt = pd.Series({h: forecast(h, first=False) for h in W}); print('the same with the December 2016 and 2017 files as REPLACED in March 2018: form', round(float((alt - O.form).abs().max()), 2), ' headlast', round(max(abs(r(h, 1) * vol(h, 'c', 'HEAD', FILES[False]) / vol(prev(h), 'c', 'HEAD', FILES[False]) - O.S_headlast[h]) for h in W), 2))
    print('\naverage miss of simple forecasts, 21 counted:', {s: round(float(M(s)[C].mean()), 2) for s in S})
    V = {'counted': C, '2012-2019': C & (yr < 2020), 'since 2024': C & (yr > 2023), 'proven dates': C & ok, 'proven, without 2 replaced files': C & ok & ~P.index.isin(['2024-H1', '2025-H2']), 'not proven': C & ~ok, 'without June 2026': C & (P.index != '2026-H1'), '2020-2023': ~C, 'all 29': C | True}
    for f in ('form', 'F_yearago', 'F_mean'): print(f'\n{f} against headlast'); [print(f'  {n:34}', rec(f, 'headlast', k)) for n, k in V.items()]
    print('\nform against each rival, counted'); [print(f'  {s:9}', rec('form', s, C)) for s in S]
    print('\nPARENT rivals'); has = P.p_seq.notna(); y20 = pd.Series(yr >= 2020, P.index)
    for n, k in {'all 15 since 2019': has, 'counted (7)': C & has, 'since 2024 (5)': C & (yr > 2023), '2020 to 2023 (8)': has & ~C, '13 since 2020': has & y20}.items(): print(f'  {n:20} form {M("form")[k].mean():.3f} headlast {M("headlast")[k].mean():.3f}  ' + '  '.join(f'{p} {M(p)[k].mean():.3f} (form wins {int((M("form") < M(p))[k].sum())}/{int(k.sum())})' for p in PA))
    for p in PA: mix = M(p).where(C & has, M('headlast')); w = M('form') < mix; print(f'  headlast before 2019, {p} from 2019: {int(w[C].sum())}/21, {M("form")[C].mean():.2f} v {mix[C].mean():.2f}, last 8 {int(w[[h for h in W if C[h]][-8:]].sum())}/8')
    best = pd.concat([M(c) for c in ('headlast', 'p_yoy', 'p_seq')], axis=1)[C & (yr > 2023)]; print('  since 2024, misses by half:\n' + pd.concat([M('form'), M('last'), M('headlast'), M('p_yoy'), M('p_seq'), M('p_mean')], axis=1, keys=['form', 'last', 'headlast', 'p_yoy', 'p_seq', 'p_mean'])[C & has].round(2).to_string())
    d = (M('headlast') - M('form'))[C]; print('\nMARGINS under 0.5 points:', d[d.abs() < .5].round(2).to_dict(), '\nunder 1 point:', d[d.abs() < 1].round(2).to_dict()); print('halves lost:', d[d < 0].round(2).to_dict())
    print('\nSWITCHES against headlast: counted | proven')
    def sw(label, **k): m = (pd.Series({h: forecast(h, **k) for h in W}) / P.actual - 1).abs() * 100; print(f'  {label:52}', rec(m, 'headlast', C), ' | ', rec(m, 'headlast', C & ok), ' | since 2024 ', rec(m, 'headlast', C & (yr > 2023))[:18])
    for b in (3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 20, 25, 30, 1e9): sw(f'bulk {b:g} tonnes a container', bulk=b)
    sw('base = year ago', n=2); sw('no currency', fx=False); sw('volumes flat, currency only', flat=True); sw('Brazil never apart', apart=False); sw('Chiwan boxes left in', chiwan='none'); sw('only the part of Chiwan still in the file taken off (18%)', chiwan=.18); sw('new terminals ignored in their first half', joins='skip'); sw('no currency, volumes flat (= last half)', fx=False, flat=True)
    k = C & ~P.index.isin(['2018-H1', '2018-H2']); print('\nwithout 2018:', rec('form', 'headlast', k)); k = C & ~P.index.isin(['2017-H2', '2018-H1', '2018-H2', '2024-H1', '2024-H2']); print('without five deal halves:', rec('form', 'headlast', k))
    s = (P.form / P.actual - 1) * 100; print('signed misses since 2024:', s[C & (yr > 2023)].round(1).to_dict())
    dd = {h: (pd.Timestamp(rel[h]) - pd.Timestamp(fd[h])).days for h in W if C[h] and fd[h]}; print('lead, days from first upload:', dd, '; H1 median', np.median([v for h, v in dd.items() if h[-1] == '1']), ' H2 median', np.median([v for h, v in dd.items() if h[-1] == '2']))
    print('\nTHE PARENT TABLE against its papers (each figure looked up to 0.001m in papers printed by then; the 2019 and early 2021 quarters come from later annual reports)')
    papers = {os.path.basename(p)[7:15]: re.sub(r'(?<=\d) (?=,)', '', open(p, encoding='utf-8').read()) for p in glob.glob(TXT + 'parent_*.txt')}
    seen = {}
    for d, t in papers.items():
        for x in re.findall(r'\d{1,3}(?:,\d{3}){2,3}\.\d\d', t): seen.setdefault(round(float(x.replace(',', '')) / 1e6, 3), set()).add(d)
    near = lambda v: sorted({d for k, ds in seen.items() if abs(k - v) < .0015 for d in ds})
    for h in A.index: print(' ', h, 'quarter in', near(A.quarter[h]) or 'NOT FOUND (split over two lines, read by eye)', '| year-ago quarter in', near(A.quarter_yearago[h]) or 'NOT FOUND (split over two lines, read by eye)')
    k = C & (yr > 2023)
    for x in (.93, .97, 1.03, 1.07):                                    # the missing October to December quarter, as a multiple of July to September
        z = P.p_seq.copy()
        for h in ('2024-H1', '2025-H1', '2026-H1'): z[h] = P.p_seq[h] * 2 / (1 + x)
        e = (z / P.actual - 1).abs() * 100; print(f'  p_seq if the missing quarter was {x} of the one before: since 2024 {e[k].mean():.2f}, form wins {int((M("form") < e)[k].sum())}/5; counted since 2019 {e[C & has].mean():.2f}')
    print('\nWHEN WERE THE SAVED VOLUME FILES MADE? (creation date inside each PDF, Hong Kong time)'); import pdfplumber
    late = []
    for h in W:
        m = h[:4] + ('06' if h[-1] == '1' else '12'); p = HERE + '/data/' + (f'first/{m}.pdf' if os.path.exists(HERE + f'/data/first/{m}.pdf') else f'volumes/{m}.pdf')
        with pdfplumber.open(p) as d: c = d.metadata['CreationDate'][2:10]
        c = f'{c[:4]}-{c[4:6]}-{c[6:]}'; after = c > rel[h]; late.append(h) if after else None
        if h < '2016-H2' or after or h in ('2022-H1', '2024-H1', '2025-H2'): print(f'  {h}  made {c}  results {rel[h]}  {"AFTER the results" if after else "before"}')
    late = pd.Series(P.index.isin(late), P.index); print('  made after the results:', list(P.index[late & C])); print('  counted halves without them:', rec('form', 'headlast', C & ~late)); print('  only the 13 dated halves  :', rec('form', 'headlast', C & ok), ' against last half:', rec('form', 'last', C & ok))
    print('  simple forecasts on the 13:', {s: round(float(M(s)[C & ok].mean()), 2) for s in S})
