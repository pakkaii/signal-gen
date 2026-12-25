"""Independent review of the Humana test (own code; shares nothing with score.py or members.py). Reads saved files only.   review.py > out_review.txt"""
import csv, io, json, pathlib, re, zipfile, datetime as dt, collections
H = pathlib.Path(__file__).resolve().parent
rd = lambda f: list(csv.DictReader(open(H / f, encoding='utf-8')))
D = dt.date.fromisoformat
def qs(a, b):
    y, k = a
    while (y, k) <= b: yield (y, k); y, k = (y, k + 1) if k < 4 else (y + 1, 1)
nm = lambda q: f'{q[0]}Q{q[1]}'
def back(q, n=1):
    i = q[0] * 4 + q[1] - 1 - n; return i // 4, i % 4 + 1

print('1. REPORTED FIGURES: first filing in facts.json against revenue.csv')
F = json.load(open(H / 'data/sec/facts.json', encoding='utf-8'))['facts']['us-gaap']
def load(tag):
    o = collections.defaultdict(list)
    for x in F[tag]['units']['USD']: o[x['start'], x['end']].append((x['filed'], x['val'] / 1e6, x['form'], x['accn']))
    return {k: sorted(v) for k, v in o.items()}
prem, rev = load('PremiumsEarnedNet'), load('Revenues')
B = {1: '01-01', 2: '04-01', 3: '07-01', 4: '10-01'}; E = {1: '03-31', 2: '06-30', 3: '09-30', 4: '12-31'}
def q_first(o, q):
    k = (f'{q[0]}-{B[q[1]]}', f'{q[0]}-{E[q[1]]}')
    if q[1] < 4: return o[k][0][1], o[k][0][0], o[k]
    y, n = o[f'{q[0]}-01-01', f'{q[0]}-12-31'][0], o[f'{q[0]}-01-01', f'{q[0]}-09-30'][0]
    return y[1] - n[1], y[0], o.get(k, [])
REV = {r['period']: r for r in rd('revenue.csv')}; V, T, RD = {}, {}, {}
for q in qs((2013, 4), (2026, 3)):
    a, fa, all_a = q_first(prem, q); b, fb, all_b = q_first(rev, q); r = REV[nm(q)]
    V[q], T[q], RD[q] = float(r['value']), float(r['total_revenue']), D(r['release_date'])
    later = sorted({round(x[1]) for x in all_a} - {round(a)}); lt = sorted({round(x[1]) for x in all_b} - {round(b)})
    if abs(a - V[q]) > .5 or abs(b - T[q]) > .5 or later or lt or not 0 <= (D(fa) - RD[q]).days <= 25:
        print(' ', nm(q), 'premiums', a, 'table', V[q], 'first filed', fa, 'release', RD[q], '| later different premiums', later, '| revenue', b, T[q], 'later', lt)
print('  (lines above: a mismatch, a later revision, or a filing more than 25 days after the release)')
print('2. RESULTS DATES: 8-K with item 2.02 on the release date?')
fil = rd('filings.csv'); k202 = {r['filed'] for r in fil if r['form'] == '8-K' and '2.02' in r['items']}
print('  no 2.02 filing on the day:', [(nm(q), str(d)) for q, d in RD.items() if str(d) not in k202 and q >= (2014, 4)])

print('3. MEMBERS: own count from the zips against members_monthly.csv')
MM = {r['month']: r for r in rd('members_monthly.csv')}; MEM, STAMP = {}, {}; bad = 0; blank = collections.Counter(); alt = collections.Counter(); odd = collections.Counter(); PCT = {}
for f in sorted((H / 'data/zips').glob('plan_*.zip')):
    m = f.stem[5:12]
    if len(f.stem) > 12: continue
    z = zipfile.ZipFile(f); n = [i for i in z.infolist() if i.filename.lower().endswith('.csv')][0]; STAMP[m] = dt.date(*n.date_time[:3])
    rows = csv.reader(io.TextIOWrapper(z.open(n), encoding='latin-1')); h = [c.strip() for c in next(rows)]; c = collections.Counter()
    for r in rows:
        d = dict(zip(h, (x.strip() for x in r))); txt = ' '.join(d.get(k, '') for k in ('Parent Organization', 'Organization Name', 'Organization Marketing Name', 'Plan Name')).lower()
        if 'humana' not in txt: continue
        e = d['Enrollment'].replace(',', ''); v = int(e) if e.isdigit() else 0
        if not d['Parent Organization'].lower().startswith('humana'): odd[d['Parent Organization']] += v; continue
        t, p, i = d['Organization Type'], d['Plan Type'], d['Plan ID']; emp = i.isdigit() and int(i) >= 800; D_ = d['Offers Part D'].lower() == 'yes'
        if not i.isdigit(): blank[t, p] += v
        g = 'mmp' if 'medicaid' in p.lower() or t == 'Demo' else 'linet' if 'LI NET' in t + p else 'pdp' if t == 'PDP' or 'Prescription Drug Plan' in p else 'grp' if emp else 'ind'
        c[g] += v; c['hid_' + g] += not e.isdigit(); c[g + '_d'] += v if D_ else 0
    MEM[m] = c; r = MM[m]
    for k in ('ind', 'grp', 'pdp', 'mmp', 'ind_d', 'grp_d'):
        if int(r[k]) != c[k]: bad += 1; print('  differs', m, k, c[k], r[k])
print('  months', len(MEM), 'differences', bad, '| no plan number:', dict(blank), '| Humana name, other parent:', dict(odd))
need = [m for m in MEM if m >= '2017-12']; print('  hidden plans per month, most:', max(sum(MEM[m]['hid_' + g] for g in ('ind', 'grp', 'pdp')) for m in need), '; if each had 10 members, at most', 10 * max(MEM[m]['hid_ind'] for m in need), 'individual members')
print('  biggest month-to-month moves inside a year, individual:', sorted(((round(100 * (MEM[b]['ind'] / MEM[a]['ind'] - 1), 2), b) for a, b in zip(list(MEM), list(MEM)[1:]) if b[5:] != '01'), key=lambda x: -abs(x[0]))[:4])
def avg(q, k): return sum(MEM[f'{q[0]}-{m:02}'][k] for m in range(q[1] * 3 - 2, q[1] * 3 + 1)) / 3

print('4. TIMING: table date inside each month file, and what proves the forecast date')
FI = {r['month']: r for r in rd('files.csv')}; from email.utils import parsedate_to_datetime as PD
def fdate(q, strict=True):
    m = f'{q[0]}-{q[1] * 3:02}'; s = FI[m]['server_date']; a = dt.date(q[0], q[1] * 3, 1)
    if s:
        d = PD(s).date()
        if a <= d <= a + dt.timedelta(days=41) and d.month in (a.month, a.month % 12 + 1) and (d.month == a.month or d.day <= 10): return d, 'server'
    return a.replace(day=15), 'assumed'
CNT = [q for q in qs((2018, 2), (2026, 3)) if not 2020 <= q[0] <= 2023]; Y19 = [(2018, 1)] + CNT
for q in Y19:
    d, how = fdate(q); ms = [f'{q[0]}-{m:02}' for m in range(q[1] * 3 - 2, q[1] * 3 + 1)]
    if how == 'assumed' or max(STAMP[m] for m in ms) > d: print('  ', nm(q), 'date', d, how, '| tables made', [str(STAMP[m]) for m in ms], '| server date now', FI[ms[2]]['server_date'] or 'none')
L = [(RD[q] - fdate(q)[0]).days for q in CNT]; print('  lead, counted quarters: shortest', min(L), 'longest', max(L), '; server-dated', sum(fdate(q)[1] == 'server' for q in CNT), 'assumed', sum(fdate(q)[1] == 'assumed' for q in CNT))
print('  other company notices (8-K, not results) between forecast date and results:', [(nm(q), r['filed'], r['items']) for q in CNT for r in fil if r['form'] == '8-K' and str(fdate(q)[0]) <= r['filed'] < str(RD[q]) and '7.01' in r['items']])

PR = {r['period']: r for r in rd('products.csv')}; ST = {int(r['year']): {k: float(v) for k, v in r.items() if k in ('ma_change', 'coding_added', 'bid', 'base_premium') and v} for r in rd('steps.csv')}
AS = sorted(rd('annual_split.csv'), key=lambda r: r['public']); G = sorted(rd('guidance.csv'), key=lambda r: r['issued'])
K = ('ind', 'grp', 'pdp')
def split(b, d):
    r = PR.get(nm(b))
    if r and D(r['public']) <= d: return {k: float(r[k]) for k in K}
    a = [x for x in AS if D(x['public']) <= d][-1]; return {k: float(a[k]) / float(a['total']) * V[b] for k in K}
def form(q, av=avg, grow=True, hist=None):
    b, d = back(q), fdate(q)[0]; r = split(b, d); o = V[b] - sum(r.values()); y = q[0]; f = o
    for k in K:
        x = r[k] * (av(q, k) / av(b, k) if grow else 1)
        if q[1] == 1:
            if k == 'pdp': x *= ST[y]['bid'] / ST[y - 1]['bid']
            else:
                x *= 1 + (ST[y]['ma_change'] + ST[y]['coding_added']) / 100
                sub = (ST[y]['bid'] - ST[y]['base_premium']) - (ST[y - 1]['bid'] - ST[y - 1]['base_premium']); x += sub * 3 * av(q, k + '_d') / 1e6 / (1 if grow else av(q, k) / av(b, k))
        f += x
    return f
def guid(q, extra=()):
    d = fdate(q)[0]; g = [x for x in G + list(extra) if int(x['year']) == q[0] and D(x['issued']) <= d]; g.sort(key=lambda x: x['issued'])
    if not g or not g[-1]['low']: return None
    b = back(q); return ((float(g[-1]['low']) + float(g[-1]['high'])) / 2 - sum(T[q[0], i] for i in range(1, q[1]))) / (5 - q[1]) - (T[b] - V[b])
FEB18 = [dict(issued='2018-02-07', year='2018', low='55800', high='56400')]
S = {'last quarter': lambda q: V[back(q)], 'year ago': lambda q: V[back(q, 4)], 'year ago x latest growth': lambda q: V[back(q, 4)] * V[back(q)] / V[back(q, 5)], 'last quarter + last change': lambda q: 2 * V[back(q)] - V[back(q, 2)],
     'guidance': lambda q: guid(q, FEB18), 'same quarter, average of 2 years (not in study)': lambda q: (V[back(q, 4)] + V[back(q, 8)]) / 2 if back(q, 8) in V else None,
     'COMBINED last quarter, guidance in Jan-Mar': lambda q: guid(q, FEB18) if q[1] == 1 else V[back(q)], 'COMBINED last quarter, growth in Jan-Mar': lambda q: V[back(q, 4)] * V[back(q)] / V[back(q, 5)] if q[1] == 1 else V[back(q)]}
miss = lambda f, q: abs(f / V[q] - 1) * 100
def rec(qq, s, f=form):
    a = [miss(f(q), q) for q in qq]; b = [miss(S[s](q), q) for q in qq]; return sum(x < y for x, y in zip(a, b)), len(qq), sum(a) / len(a), sum(b) / len(b)
print('5. SCORE rebuilt'); P = {nm(q): p for q in qs((2017, 1), (2026, 3)) for p in rd('periods.csv') if p['quarter'] == nm(q)}
print('  largest gap to the study\'s forecast, $m:', round(max(abs(form(q) - float(P[nm(q)]['form'])) for q in qs((2017, 1), (2026, 3))), 2), '; guidance:', round(max(abs(guid(q) - float(P[nm(q)]['S_guid'])) for q in CNT), 2))
ALL = [q for q in qs((2018, 2), (2026, 3)) if guid(q) is not None]; Q1 = [q for q in CNT if q[1] == 1]; REST = [q for q in CNT if q[1] != 1]
VIEWS = {'all guided': ALL, 'counted 18': CNT, 'last 8': CNT[-8:], 'counted Jan-Mar': Q1, 'counted Apr-Dec': REST}
print(f"  {'':50}" + ''.join(f'{v:>24}' for v in VIEWS))
for s in S: print(f'  {s:50}' + ''.join('{:>8}/{:<2}{:6.2f} v{:6.2f}'.format(*rec(v, s)) for v in VIEWS.values()))
H18 = 'year ago x latest growth'
print('6. WHICH QUARTERS COUNT (against', H18, '; second line: hardest named rival on that set)')
named = list(S)[:5]; t17 = [q for q in qs((2017, 1), (2017, 4))]; stale = [(2024, 2), (2024, 3), (2024, 4)]
sets = {'as counted': CNT, 'plus 2018Q1': Y19, 'all from 2017Q1': t17 + Y19, 'without 2024Q2-Q4 (stale guidance)': [q for q in CNT if q not in stale], 'plus 2018Q1, without 2024Q2-Q4': [q for q in Y19 if q not in stale], 'without the 7 assumed dates': [q for q in CNT if fdate(q)[1] == 'server']}
for n, qq in sets.items():
    h = min((x for x in named if all(S[x](q) is not None for q in qq)), key=lambda x: rec(qq, x)[3]); w, c, a, b = rec(qq, H18); w2, c2, a2, b2 = rec(qq, h); print(f'  {n:40}{w}/{c} = {w / c:.0%}  {a:.2f} v {b:.2f} (ratio {a / b:.2f}) | hardest: {h} {w2}/{c2} {b2:.2f}')
z = [miss(guid(q), q) for q in CNT]; z0 = [0 if q in stale else x for q, x in zip(CNT, z)]; print('  guidance miss, 18 quarters:', round(sum(z) / 18, 2), '; if 2024Q2-Q4 guidance had been exactly right (upper limit, not a finding):', round(sum(z0) / 18, 2), '; wins then', sum(miss(form(q), q) < x for q, x in zip(CNT, z0)))
print('7. HOW FIRM IS 13 OF 18')
m = sorted((miss(S[H18](q), q) - miss(form(q), q), nm(q), round(abs(S[H18](q) - V[q]) - abs(form(q) - V[q]), 1)) for q in CNT); print('  margins, points and $m:', [(n, round(a, 3), d) for a, n, d in m])
def hidden(e): return lambda q, k: sum(MEM[f'{q[0]}-{i:02}'][k] + e * MEM[f'{q[0]}-{i:02}']['hid_' + k.replace('_d', '')] for i in range(q[1] * 3 - 2, q[1] * 3 + 1)) / 3
two = lambda q, k: sum(MEM[f'{q[0]}-{i:02}'][k] for i in range(q[1] * 3 - 2, q[1] * 3)) / 2
def alt2(q, k): return two(q, k)
for n, av in {'hidden plans counted as 5 members': hidden(5), 'hidden plans counted as 10 members': hidden(10), 'first two months of each quarter only': alt2}.items(): r = rec(CNT, H18, lambda q: form(q, av)); q = (2018, 2); print(f'  {n:40}{r[0]}/{r[1]} {r[2]:.2f} v {r[3]:.2f}; 2018Q2 won: {miss(form(q, av), q) < miss(S[H18](q), q)}')
r = rec(CNT, H18, lambda q: form(q, grow=False)); print(f'  members frozen at last quarter: {r[0]}/{r[1]} {r[2]:.2f} v {r[3]:.2f}; Apr-Dec it is "same as last quarter"')
r1 = rec(REST, 'last quarter'); g = [(form(q) / V[back(q)] - 1, V[q] / V[back(q)] - 1) for q in REST]; print('  Apr-Dec: change called in the right direction', sum(a * b > 0 for a, b in g), 'of', len(g), '; forecast above actual in', sum(form(q) > V[q] for q in REST))
mixf = lambda q: S['guidance'](q) if q[1] == 1 else form(q); r = rec(CNT, 'COMBINED last quarter, guidance in Jan-Mar', mixf); print(f'  our form Apr-Dec + guidance Jan-Mar against the combined rival (ties in Jan-Mar are not wins): {r[2]:.2f} v {r[3]:.2f}, wins {r[0]} of 14 that differ')
print('8. MEMBERS against Humana\'s own 30 September counts (documents 1762246 p46, 2237328 p41, 3688075 p48)')
for y, c in {2024: (5659200, 546700, 2315700), 2025: (5237300, 569800, 2446200), 2026: (6456900, 728300, 4027500)}.items(): print('  ', y, {k: f'{MEM[f"{y}-09"][k]} CMS September v {h} ({100 * (MEM[f"{y}-09"][k] / h - 1):+.1f}%)' for k, h in zip(K, c)})
print('9. PRODUCT SPLIT: 2023Q4 from print available before 13 March 2024 (10-K of 15 February 2024, document 322087 p117, less nine months, 1762246 p46):', [a - b for a, b in ((78837, 59195), (6869, 5192), (2189, 1677))], 'table', [PR['2023Q4'][k] for k in K])
print('10. THE DECIDING QUARTER, 2018Q2'); q = (2018, 2); a, b = form(q), S[H18](q)
print(f'  our forecast {a:.2f}, rival {b:.2f}, halfway point {(a + b) / 2:.2f}, printed {V[q]:.0f} (rounded to the nearest million, so {V[q] - .5} to {V[q] + .5}): below the halfway point the quarter is lost')
fl = [x for x in CNT if x != q]; print('  one flipped quarter:', f'12/18 = {12 / 18:.0%}; two flipped 11/18 = {11 / 18:.0%}; caution bar (miss at least 10% smaller, half won) still met:', rec(CNT, H18)[2] <= .9 * rec(CNT, H18)[3])
print('  2018Q1 with the guidance range of 7 February 2018 (350372 p18: "no change"): guidance', round(guid((2018, 1), FEB18)), 'our miss', round(miss(form((2018, 1)), (2018, 1)), 2), 'rival', round(miss(S[H18]((2018, 1)), (2018, 1)), 2))
print('11. ORDER OF WORK (file times; first commits: rules 14:45:38, inputs 15:34:20, score 15:37:50, 25 December 2026, +0800)')
t = lambda p: dt.datetime.fromtimestamp((H / p).stat().st_mtime).strftime('%H:%M:%S')
print('  ', {p: t(p) for p in ('data/sec/facts.json', 'frozen_choices.json', 'score.py', 'make_inputs.py', 'revenue.csv', 'frozen_amendment.json', 'data/zips/plan_2018-03.zip', 'data/zips/plan_2017-10.zip', 'members.py', 'members_monthly.csv', 'out_first.txt', 'extra.py')})
