"""Independent review of the Atlas Honda test. Own code written from frozen_choices.json; imports neither score.py nor trio_score.py.
Run from anywhere: python review.py   (reads files in this folder and PAMA's workbook under ../c_millat; writes nothing)."""
import csv, datetime as dt, math, pathlib, random, re
import openpyxl
H = pathlib.Path(__file__).resolve().parent
rows = list(csv.DictReader(open(H / 'extraction/atlas_reported.csv', encoding='utf-8')))
idx = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
name = lambda i: f'{i // 4}Q{i % 4 + 1}'
NS = {idx(r['quarter']): float(r['net_sales_m']) for r in rows}
DATE = {idx(r['quarter']): dt.date.fromisoformat(r['results_date']) for r in rows}
COMP = {idx(r['quarter']) for r in rows if r['first_printed'] == 'no'}
UN = {r['month']: int(r['units']) for r in csv.DictReader(open(H / 'extraction/units_monthly.csv'))}
SEEN = {'2025Q2', '2026Q2', '2026Q3'}
mean = lambda x: sum(x) / len(x)


def months(i): return [f'{i // 4}-{i % 4 * 3 + k:02d}' for k in (1, 2, 3)]
def fdate(i, day): y, m = (i // 4, i % 4 * 3 + 4); return dt.date(y + (m > 12), m - 12 * (m > 12), day)


def table(U=UN, day=12, comp_lag=60, Q=None):
    out = []
    for i in range(idx('2015Q3'), idx('2026Q3') + 1):
        fd = fdate(i, day); used = []
        def v(k):
            d = DATE.get(k)
            if k in COMP: y, m = k // 4, k % 4 * 3 + 4; d = dt.date(y + (m > 12), m - 12 * (m > 12), 1) + dt.timedelta(days=comp_lag - 1)
            ok = d is not None and d <= fd; used.append((k, ok)); return NS[k] if ok else math.nan
        b = lambda k: Q[k] if Q and k in Q else sum(U[m] for m in months(k))
        r = dict(q=name(i), i=i, act=NS[i], lead=(DATE[i] - fd).days, bikes=b(i), form=b(i) * v(i - 1) / b(i - 1), S_last=v(i - 1), S_yearago=v(i - 4),
                 S_growth=v(i - 4) * v(i - 1) / v(i - 5) if i - 5 in NS else math.nan, S_avg2y=(v(i - 4) + v(i - 8)) / 2 if i - 8 in NS else math.nan)
        r['out'] = not 2020 <= i // 4 <= 2023; r['ratio_chg'] = (NS[i] / b(i)) / (NS[i - 1] / b(i - 1)) - 1; r['bike_chg'] = b(i) / b(i - 1) - 1
        r['late'] = [name(k) for k, ok in used if not ok]; r['comp'] = [name(k) for k, ok in used if k in COMP]; out.append(r)
    for r in out: r['last8'] = r['i'] > out[-1]['i'] - 8
    return out


S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
def miss(r, c): return abs(r[c] / r['act'] - 1) * 100
def pick(T):
    pre = [r for r in T if r['out'] and not r['last8'] and all(r[s] == r[s] for s in S)]
    m = {s: mean([miss(r, s) for r in pre]) for s in S}; return min(m, key=m.get), m, len(pre)
def won(r, c): return miss(r, 'form') < miss(r, c) and r['lead'] > 0
def rec(T, c):
    T = [r for r in T if r[c] == r[c]]
    return (sum(won(r, c) for r in T), len(T), mean([miss(r, 'form') for r in T]), mean([miss(r, c) for r in T])) if T else (0, 0, 0, 0)
def show(lab, T, c='S_growth'): w, n, a, b = rec(T, c); print(f'  {lab:52}{w:3}/{n:<3}= {w / max(n, 1):4.0%}  miss {a:5.2f} v {b:5.2f}  ({c})')
def bars(T, c):
    o = [r for r in T if r['out']]; l = [r for r in T if r['last8']]; w, n, a, b = rec(o, c); ou = rec([r for r in o if r['q'] not in SEEN], c); lu = rec([r for r in l if r['q'] not in SEEN], c)
    return dict(share=w >= .7 * n and n >= 12, last8=rec(l, c)[0] >= 5, smaller=a < b, unseen=ou[0] >= .7 * ou[1], unseen_last8=lu[0] >= 4), (w, n, rec(l, c)[0], ou[0], ou[1], lu[0])


T = table(); hard, hm, npre = pick(T); O = [r for r in T if r['out']]; L = [r for r in T if r['last8']]
print('1. REBUILD: hardest', hard, {k: round(v, 2) for k, v in hm.items()}, 'on', npre)
P = {r['quarter']: r for r in csv.DictReader(open(H / 'periods.csv'))}; bad = []
for r in T:
    p = P[r['q']]
    for a, b in (('act', 'actual'), ('bikes', 'bikes'), ('form', 'form')) + tuple((s, s) for s in S):
        x = float(p[b]) if p[b] else math.nan
        if not (x != x and r[a] != r[a]) and not abs(x / r[a] - 1) < 6e-6: bad.append((r['q'], b, x, r[a]))
    if int(p['lead']) != r['lead'] or p['bar_is'] != hard: bad.append((r['q'], 'lead/bar'))
log = {}
for ln in open(H / 'score_first_run.txt', encoding='utf-8'):
    m = re.match(r'\s*(20\d\dQ\d)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+S_growth\s+NaN\s+(\S+)\s+(\S+)(.*)', ln)
    if m: log[m[1]] = (float(m[4]), float(m[5]), float(m[6]), float(m[7]), 'yes' in m[8])
for r in T:
    g = log[r['q']]; mine = (r['form'], r[hard], (r['form'] / r['act'] - 1) * 100, (r[hard] / r['act'] - 1) * 100)
    if any(abs(x - y) > .0051 for x, y in zip(g[:4], mine)) or g[4] != won(r, hard): bad.append((r['q'], 'log', g, mine))
print('   mismatches against periods.csv and the printed table:', bad or 'none', f'({len(T)} quarters)')
for lab, X in (('outside 2020-23', O), ('last 8', L), ('outside, before last 8', [r for r in O if not r['last8']]), ('outside, not seen (3 seen)', [r for r in O if r['q'] not in SEEN]),
               ('last 8, not seen', [r for r in L if r['q'] not in SEEN]), ('all', T), ('2020-23', [r for r in T if not r['out']]), ('2015-2019', [r for r in T if r['q'] < '2020']), ('2024 on', [r for r in T if r['q'] > '2024'])): show(lab, X)
print('   bars', *bars(T, hard))

print('\n2. SOURCE: first figure on the statement line, against the csv')
NUM = r'\d{1,3}(?:,\d{3})+'
for r in rows:
    if r['first_printed'] == 'no': continue
    t = (H / 'data' / r['source_file'].replace('.pdf', '.txt')).read_text(encoding='utf-8', errors='replace')
    pg = t.split('\f')[int(r['page']) - 1]; ln = re.search(rf'^\W*(Sales(?: *[-–] *net)?)(?: +\d\d?)? +({NUM})(?: +({NUM}))?(?: +({NUM}))?(?: +({NUM}))?', pg, re.M)
    k = [int(x.replace(',', '')) for x in ln.groups()[1:] if x]; val = k[0]; how = 'quarter column'
    if r['quarter'].endswith('Q1'):
        q4 = next(x for x in rows if x['quarter'] == f"{int(r['quarter'][:4]) - 1}Q4"); pg2 = (H / 'data' / q4['source_file'].replace('.pdf', '.txt')).read_text(encoding='utf-8', errors='replace').split('\f')[int(q4['page']) - 1]
        k2 = [int(x.replace(',', '')) for x in re.search(rf'^\W*Sales(?: *[-–] *net)? +({NUM}) +({NUM}) +({NUM}) +({NUM})', pg2, re.M).groups()]; val = k[0] - k2[2]; how = f'{k[0]} - {k2[2]}'
    d = re.search(r'authori[sz]ed\s+for\s+issue\s+on\s+.{0,140}?([A-Z][a-z]+)\s+(\d{1,2}),.{0,140}?(20\d\d)', t, re.S)
    d = dt.datetime.strptime(' '.join(d.groups()), '%B %d %Y').date().isoformat()
    ok = val == round(float(r['net_sales_m']) * 1000) and d == r['results_date']
    if not ok or '--all' in __import__('sys').argv: print('  ', r['quarter'], ln[1], how, val, d, 'ok' if ok else 'MISMATCH')
print('   all first-printed quarters read (only mismatches listed)')

print('\n3. MOTORCYCLES')
wb = openpyxl.load_workbook(H.parent / 'c_millat/data/pama/five-years-12.xlsx', read_only=True, data_only=True); W = {}
for sn in wb.sheetnames:
    R = list(wb[sn].iter_rows(values_only=True)); k = [j for j, r in enumerate(R) if any(isinstance(c, str) and c.strip().lower() in ('honda', 'atlas honda') for c in r)]
    for j in k:
        s = R[j + 1]; n = [c for c in s if isinstance(c, (int, float))]
        if any(isinstance(c, str) and c.strip().lower().startswith('sale') for c in s) and len(n) == 13 and n[12] > 200000:
            if abs(sum(n[:12]) - n[12]) > .5: print('   printed total differs from the months', sn, sum(n[:12]), n[12])
            for a in range(12): W[f'{int(sn[:4]) + (a > 5)}-{(a + 6) % 12 + 1:02d}'] = int(n[a])
cmpd = [m for m in UN if m in W]; print('   months read independently', len(cmpd), 'of', len(UN), '; differing:', [m for m in cmpd if W[m] != UN[m]], '; not in workbook:', [m for m in UN if m not in W and m >= '2014'])
print('   July-September 2026 (PDF rendered and read by eye): 150063 153236 167100;', [UN[f'2026-0{k}'] for k in (7, 8, 9)])
FY = {2016: 790441, 2017: 920671, 2018: 1088401, 2019: 1135840, 2020: 1060029, 2023: 1111112, 2025: 1196201, 2026: 1585289}   # units sold, company annual reports
for y, c in FY.items(): p = sum(sum(UN[m] for m in months(i)) for i in range(idx(f'{y - 1}Q2'), idx(f'{y}Q1') + 1)); print(f'   year to March {y}: company {c}, PAMA {p}, gap {p - c} ({(p / c - 1) * 100:+.2f}%)')
CQ = {'2024Q2': 278584, '2024Q3': 270886, '2024Q4': 316799, '2025Q1': 329932, '2025Q2': 360667, '2025Q3': 366698, '2025Q4': 423657, '2026Q1': 434267}   # company's own quarterly units, annual reports 2025 and 2026
print('   company quarter less PAMA quarter:', {k: v - sum(UN[m] for m in months(idx(k))) for k, v in CQ.items()})
X = table(Q={idx(k): v for k, v in CQ.items()}); print('   bars with the company\'s own counts for those 8 quarters', *bars(X, hard))
random.seed(1)
for s in (.005, .01, .02, .03, .05):
    n = 1000; a = b = 0
    for _ in range(n):
        Z = table({m: u * (1 + random.gauss(0, s)) for m, u in UN.items()}); B, _c = bars(Z, hard); a += all((B['share'], B['last8'], B['smaller'])); b += all(B.values())
    print(f'   random error {s:.1%} per month: standard bars hold {a / n:.0%}, with the extra condition {b / n:.0%}')

print('\n4. LOOK-AHEAD')
print('   inputs not yet public on the 12th:', [(r['q'], r['late']) for r in T if r['late']] or 'none')
print('   quarters using comparative-only figures:', [(r['q'], r['comp']) for r in T if r['comp']])
for lag in (60, 100, 366, 480):
    Z = table(comp_lag=lag); z = [r for r in Z if r['out']]; print(f'   comparatives public after {lag} days: scored against growth', rec(z, 'S_growth')[:2])
show('without any quarter using a comparative-only figure', [r for r in O if not [q for q in r['comp']]])
for d in (12, 15, 20, 22, 23, 24, 25, 26): Z = table(day=d); print(f'   posted on day {d}: bars', *bars(Z, hard), 'shortest lead', min(r['lead'] for r in Z))

print('\n5. ATTACK')
for lab, X in (('2015-2019', [r for r in T if r['q'] < '2020']), ('2020-2023', [r for r in T if not r['out']]), ('Oct 2021 - Dec 2023 (fast price rises)', [r for r in T if '2021Q4' <= r['q'] < '2024']), ('2024 on', [r for r in T if r['q'] > '2024']), ('last 8', L), ('outside 2020-23', O)):
    c = min((s for s in S), key=lambda s: mean([miss(r, s) for r in X if r[s] == r[s]])); show('best simple in ' + lab, X, c); show('   last quarter unscaled, ' + lab, X, 'S_last')
w = [(min(miss(r, s) for s in S if r[s] == r[s]), miss(r, 'form')) for r in O]; print('  outside, against the closest of the four picked after the fact each quarter:', sum(b < a for a, b in w), len(w), f'miss {mean([b for a, b in w]):.2f} v {mean([a for a, b in w]):.2f}')
for r in T: r['mix'] = (r['S_last'] + r['S_growth']) / 2; r['drift'] = r['S_last'] * (NS[r['i'] - 1] / NS[r['i'] - 5]) ** .25
show('outside, average of last quarter and growth', O, 'mix'); show('outside, last quarter plus a quarter of yearly growth', O, 'drift'); show('last 8, that same drift forecast', L, 'drift')
res = []
for r in T:
    if r['out']:
        Z = [x for x in T if x is not r]; h = pick(Z)[0]; w_, n_, *_r = rec([x for x in Z if x['out']], h); res.append((w_ / n_, w_, n_, r['q'], h))
print('   drop any one quarter: worst', min(res), 'best', max(res), 'benchmarks', {x[4] for x in res})
pt = sorted(((miss(r, hard) - miss(r, 'form')), r['q']) for r in O if won(r, hard)); print('   narrowest wins (points)', [(q, round(d, 2)) for d, q in pt[:6]])
for lab, X in (('outside 2020-23', O), ('2015-2019', [r for r in O if r['q'] < '2020']), ('2024 on', [r for r in O if r['q'] > '2024']), ('Oct 2021 - Dec 2023', [r for r in T if '2021Q4' <= r['q'] < '2024'])):
    print(f"   {lab:22} average size of quarterly change: bikes {mean([abs(r['bike_chg']) for r in X]):.1%}, sales per bike {mean([abs(r['ratio_chg']) for r in X]):.1%}, largest {max(abs(r['ratio_chg']) for r in X):.1%}; form too low {sum(r['form'] < r['act'] for r in X)}/{len(X)}")
small = [r for r in O if abs(r['bike_chg']) < .05]; big = [r for r in O if abs(r['bike_chg']) >= .05]; show('bikes moved under 5% in the quarter', small); show('bikes moved 5% or more', big); show('bikes moved under 5%, v last quarter', small, 'S_last')
print('   losses:', [(r['q'], f"form {(r['form'] / r['act'] - 1) * 100:+.2f}", f"growth {(r[hard] / r['act'] - 1) * 100:+.2f}", f"sales per bike {r['ratio_chg']:+.1%}") for r in T if not won(r, hard)])
K = {f'{y}Q{k}' for y in range(2015, 2020) for k in (2, 4) if (y, k) != (2019, 4)} | {'2016Q3', '2017Q1'} | SEEN   # printed or shown in the scout and challenge notes
show('outside, sales figure not in any scout note', [r for r in O if r['q'] not in K]); show('outside, sales figure was in a scout note', [r for r in O if r['q'] in K]); show('2024 on, not seen', [r for r in O if r['q'] > '2024' and r['q'] not in SEEN])
B, c = bars(T, hard); print('\n6. FROZEN BAR', B, c); n = 0
for r in [x for x in L if x['q'] not in SEEN and won(x, hard)]: n += 1; print(f"   if {r['q']} (won by {miss(r, hard) - miss(r, 'form'):.2f} points) flipped: unseen last 8 = 3 of 5, fails the extra condition")
