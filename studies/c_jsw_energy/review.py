"""Independent rebuild for the review (26 December 2026). Shares no code with score.py: station files are read again from the spreadsheets,
the rules come from frozen_choices.json. Prints percent misses and counts only; reported figures stay in data/."""
import csv, datetime as dt, glob, itertools, pathlib, re, subprocess, warnings
import pandas as pd
warnings.simplefilter('ignore'); H = pathlib.Path(__file__).resolve().parent
COAL = {'TORANGALLU TPS(SBU-I)': 'T1', 'TORANGALLU TPS(SBU-II)': 'T2', 'JSW RATNAGIRI TPP': 'RAT', 'JALIPA KAPURDI TPP': 'BAR', 'UTKAL TPP (IND BARATH)': 'UTK', 'IND BARATH TPP': 'UTK',
        'JSW ENERGY UTKAL LIMITED': 'UTK', 'AKALTARA TPS': 'MAH', 'JSW MAHANADI POWER COMPANY LIMITED': 'MAH', 'BANDAKHAR TPP': 'BAN'}
WATER = {'KARCHAM WANGTOO HPS': 'KAR', 'BASPA HPS': 'BAS', 'KUTEHR HPS': 'KUT', 'TIDONG HPS': 'TID'}
norm = lambda s: re.sub(r'\s+', '', s.upper()); NAME = {norm(k): v for k, v in {**COAL, **WATER}.items()}; TH = set(COAL.values()); HY = set(WATER.values())

def sheet(p):
    d = pd.read_excel(p, header=None); acts = [c for r in range(12) for c in d.columns if str(d.iat[r, c]).strip().upper().startswith('ACTUAL')]
    val = max(acts); out, cap = {}, {}                              # last ACTUAL column = April 1 till date
    for _, r in d.iterrows():
        t = [str(x) for x in r if isinstance(x, str) and x.strip()]
        if t and norm(t[0]) in NAME:
            k = NAME[norm(t[0])]; assert k not in out, (p, k); out[k] = float(r[val]) if pd.notna(r[val]) else 0.0; cap[k] = next((float(x) for x in r if isinstance(x, (int, float)) and pd.notna(x)), None)
    return out, cap
def qi(s): return int(s[:4])*4+int(s[-1])-1
def qn(i): return f'{i//4}Q{i%4+1}'
cum, cap = {}, {}
for p in glob.glob(str(H/'data/dgr/*.xls')):
    y, m = map(int, re.search(r'dgr2_(\d{4})-(\d\d)', p).groups()); cum[y*4+m//3-1], cap[y*4+m//3-1] = sheet(p)
opening = {'MAH': (qi('2025Q1'), sheet(H/'data/dgr_extra/dgr2_2025-03-05.xls')[0]['MAH']), 'BAN': (qi('2026Q3'), sheet(H/'data/dgr_extra/dgr2_2026-08-05.xls')[0]['BAN'])}
flow = {}
for q in cum:
    if q % 4 != 1 and q-1 not in cum: continue
    f = {}
    for k, v in cum[q].items():
        if k in opening and q < opening[k][0]: continue
        f[k] = v-(opening[k][1] if k in opening and q == opening[k][0] else 0 if q % 4 == 1 else cum[q-1].get(k, 0))
    flow[q] = f
S = {q: (sum(v for k, v in f.items() if k in TH), sum(v for k, v in f.items() if k in HY)) for q, f in flow.items()}
old = {(r['quarter_end'], r['station']): float(r['april_to_date_mu']) for r in csv.DictReader(open(H/'stations_april_to_date.csv'))}
mx = max(abs(sum(cum[q].values())-sum(v for (d, s), v in old.items() if qi(f"{d[:4]}Q{int(d[5:7])//3}") == q)) for q in cum)
print(f'1. Station files read again: {len(cum)} quarter ends; largest gap to the committed table, all plants of a quarter added: {mx:.2f} million units')
print('   Ratnagiri megawatts covered:', {qn(q): cap[q]['RAT'] for q in sorted(cap) if qn(q) in ('2018Q1', '2021Q2', '2021Q3', '2021Q4', '2026Q3')})

rows = {qi(r['quarter']): r for r in csv.DictReader(open(H/'data/revenue.csv', encoding='utf8'))}; D = dt.date.fromisoformat
T = {q: float(r['thermal']) for q, r in rows.items()}; W = {q: float(r['hydro']) for q, r in rows.items()}; A = {q: T[q]+W[q] for q in rows}
RAT = {q: float(r['ratnagiri']) for q, r in rows.items() if r['ratnagiri']}
print('2. Slides on disk (date on the first page; thermal total, hydro and Ratnagiri all found on the generation pages; before 2020 the four plants and the grand total):'); okn = 0
for q in [qi(x) for x in '2018Q2 2018Q3 2018Q4 2019Q1 2019Q2 2019Q3 2019Q4 2023Q4 2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1'.split()]:
    r = rows[q]; pages = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(H/f'data/docs/{qn(q)}_pres.pdf'), '-'], capture_output=True).stdout.decode('utf8', 'replace').split('\f')
    d = D(r['release_date']); dated = bool(re.search(rf"{d.day}(st|nd|rd|th)?\s+{d:%B},?\s+{d.year}|{d:%B}\s+{d.day},\s+{d.year}", ' '.join(pages[:2])))
    g = ' '.join(p for p in pages if re.search(r'Net\s+Generation', p, re.I) and re.search('Ratnagiri|Hydro', p)); nums = re.sub(r'(?<=\d),(?=\d{3})', '', g)
    want = [int(r[k]) for k in (('vijayanagar', 'ratnagiri', 'barmer', 'hydro') if q < qi('2020Q1') else ('thermal', 'hydro', 'ratnagiri'))]
    miss = [x for x in want if not re.search(rf'(?<!\d){x}', nums)]; okn += dated and not miss; print('   ', qn(q), 'date', 'ok' if dated else 'NOT FOUND', '| figures', 'ok' if not miss else f'{len(miss)} not found by the script')
print('   decks fully matched:', okn)

last = {r['quarter']: D(r['last_changed']) for r in csv.DictReader(open(H/'file_dates.csv'))}; log = {}
for r in csv.reader(open(H.parent/'c_adani_power/requests_log.csv', encoding='utf8')):
    m = re.search(r'dgr2-(\d{4})-(\d\d)-\d\d\.xls', r[3])
    if m and r[4] == '200': log[f'{m[1]}Q{int(m[2])//3}'] = pd.to_datetime(r[6]).date()
C = [q for q in rows if rows[q]['release_date'] and (qi('2018Q3') <= q <= qi('2019Q4') or q >= qi('2024Q1'))]
lead = sorted((D(rows[q]['release_date'])-last[qn(q)]).days for q in C); after = sorted((last[qn(q)]-(dt.date(q//4+(q % 4 == 3), (q % 4*3+3) % 12+1, 1)-dt.timedelta(1))).days for q in cum)
print(f'3. Timing: file dates equal to the server dates in the download log: {all(log[k] == v for k, v in last.items())}; changed {after[0]} to {after[-1]} days after the quarter; counted quarters {len(C)}, lead {lead[0]} to {lead[-1]} days, middle {lead[len(lead)//2]}')

def avail(q):
    cut = D(rows[q]['release_date'])-dt.timedelta(5); return {k for k in rows if k < q and D(rows[k]['in_print']) <= cut}
def ours(q, mode):
    known = avail(q); L = max(k for k in known if k in S); t, h = S[q]; tl, hl = S[L]
    if mode == 'main': return (t+h)*A[L]/(tl+hl)
    if mode == 'split' or L < qi('2021Q4'): return t*T[L]/tl+h*W[L]/hl
    return RAT[L]+(t-flow[q]['RAT'])*(T[L]-RAT[L])/(tl-flow[L]['RAT'])+h*W[L]/hl
# capacity owned x days, from the notices (megawatts, first day, class)
OWN = [(860, '2012-01-01', 0), (1200, '2012-01-01', 0), (1080, '2013-04-01', 0), (350, '2024-01-15', 0), (350, '2025-01-15', 0), (1800, '2025-03-06', 0), (300, '2026-08-06', 0),
       (1000, '2015-09-08', 1), (45, '2021-07-01', 1), (300, '2015-09-08', 1), (80, '2025-08-02', 1), (80, '2025-08-06', 1), (80, '2025-08-08', 1), (150, '2026-06-15', 1)]
def mwd(q, c, own=None):
    a = dt.date(q//4, q % 4*3+1, 1); b = dt.date((q+1)//4, (q+1) % 4*3+1, 1)
    return sum(m*max(0, (b-max(a, D(d))).days) for m, d, k in (own or OWN) if k == c)
def rival(q, a, b, own=None):
    """a: coal quarters averaged (or list), b: hydro quarters averaged; load x capacity; only quarters in print by the forecast date are read"""
    k = avail(q); x = 0
    for c, F, lags in ((0, T, a), (1, W, b)):
        if any(q-i not in k for i in lags): return None
        x += sum(F[q-i]/mwd(q-i, c, own) for i in lags)/len(lags)*mwd(q, c, own)
    return x
pct = lambda f, q: (f/A[q]-1)*100; mean = lambda z: sum(z)/len(z)
def table(f, r, Q):
    Q = [q for q in Q if f[q] is not None and r[q] is not None]; return sum(abs(pct(f[q], q)) < abs(pct(r[q], q)) for q in Q), len(Q), mean([abs(pct(f[q], q)) for q in Q]), mean([abs(pct(r[q], q)) for q in Q])
show = lambda t: f'{t[0]}/{t[1]}, {t[2]:.2f}% v {t[3]:.2f}%'
ALL = [q for q in rows if rows[q]['release_date'] and q in S and any(k in S for k in avail(q)) and last.get(qn(q)) and (D(rows[q]['release_date'])-last[qn(q)]).days >= 5]
F = {m: {q: ours(q, m) for q in ALL} for m in ('main', 'split', 'held')}; HARD = {q: rival(q, (1, 2, 3, 4), (4, 8)) for q in ALL}
print('4. Score, own code, against coal at the last four quarters\' load and hydro at the last two years\' same quarter:')
for m, n in (('main', 'main rule'), ('split', 'coal and hydro apart'), ('held', 'the same, Ratnagiri held')):
    Z = dict(counted=C, last8=C[-8:], first6=C[:6], y2024on=C[6:], all=ALL, y2022_23=[q for q in ALL if qi('2022Q1') <= q <= qi('2023Q4')]); print('  ', n, '|', ' | '.join(f'{k} {show(table(F[m], HARD, v))}' for k, v in Z.items()))
off = max(abs(pct(F['main'][qi(r['quarter'])], qi(r['quarter']))-float(r['MAIN'])) for r in csv.DictReader(open(H/'misses.csv'))); off2 = max(abs(pct(F['held'][qi(r['quarter'])], qi(r['quarter']))-float(r['V_ratnagiri_held'])) for r in csv.DictReader(open(H/'misses.csv')))
print(f'   largest gap to misses.csv: main {off:.2f}, held {off2:.2f} points')
print('5. Other forecasts without the plant report (own family, 60: coal lags x hydro lags):'); fam = {}
for (an, a), (bn, b) in itertools.product({'last': (1,), 'last 2': (1, 2), 'last 3': (1, 2, 3), 'last 4': (1, 2, 3, 4), 'last 6': tuple(range(1, 7)), 'last 8': tuple(range(1, 9)), 'year ago': (4,), 'half and half': (1, 4), 'last 5': tuple(range(1, 6)), 'last 3 + year ago': (1, 2, 3, 4, 4)}.items(),
                                         {'year ago': (4,), 'two years': (4, 8), 'three years': (4, 8, 12), 'last': (1,), 'last 4': (1, 2, 3, 4), '2/3 year ago': (4, 4, 8)}.items()):
    r = {q: rival(q, a, b) for q in C}
    if sum(v is not None for v in r.values()) >= 14: fam[an+' + '+bn] = r
best = sorted(fam, key=lambda k: table(F['main'], fam[k], C)[3])[:5]
both = {k: [q for q in C if fam[k][q] is not None] for k in best}
for k in best: print(f'   {k:28} main {show(table(F["main"], fam[k], C))} | held {show(table(F["held"], fam[k], C))} | the study rival on the same quarters {table(F["main"], HARD, both[k])[3]:.2f}%')
print('   Late-starting capacity: rival when every plant counts only from the first of the NEXT quarter:', show(table(F['main'], {q: rival(q, (1, 2, 3, 4), (4, 8), [(m, d if d < '2016' or d == '2021-07-01' else str(dt.date(int(d[:4])+(int(d[5:7]) > 9), (int(d[5:7])-1)//3*3 % 12+4 if int(d[5:7]) < 10 else 1, 1)), k) for m, d, k in OWN]) for q in C}, C)))
for z in ('2025-03-01', '2025-03-31'):
    print(f'   Utkal\'s second unit counted from {z} in place of 15 January:', show(table(F['main'], {q: rival(q, (1, 2, 3, 4), (4, 8), [(m, z if d == '2025-01-15' else d, k) for m, d, k in OWN]) for q in C}, C)))
def word(w, n, w8, a, b): return 'worth building' if w >= .7*n and w8 >= 5 and a < b else 'build with caution' if a <= .9*b and 2*w >= n else 'skip'
print('6. Verdict word:'); 
for m in F: a, b = table(F[m], HARD, C), table(F[m], HARD, C[-8:]); print('  ', m, word(a[0], a[1], b[0], a[2], a[3]), '| each quarter left out:', sorted({word(x[0], x[1], table(F[m], HARD, [z for z in C if z != q][-8:])[0], x[2], x[3]) for q in C for x in [table(F[m], HARD, [z for z in C if z != q])]}))
print(f'7. Ratnagiri: average share of reported coal output 2024-26 {mean([RAT[q]/T[q] for q in C[6:]]):.0%}; quarter-to-quarter change in its reported output, average size {mean([abs(RAT[q]/RAT[q-1]-1) for q in C[6:]]):.0%}')
G = lambda q: RAT[q]/flow[q]['RAT'] if flow[q]['RAT'] > 0 else float('nan')
print(f"   reported / station output at Ratnagiri: to September 2021 {min(G(q) for q in flow if q <= qi('2021Q3') and q in RAT):.2f} to {max(G(q) for q in flow if q <= qi('2021Q3') and q in RAT):.2f}; October to December 2021 {G(qi('2021Q4')):.1f}")
rest = lambda q: (T[q]-RAT[q])/(S[q][0]-flow[q]['RAT']); z = [q for q in ALL if q >= qi('2021Q4')]; print(f"   coal ratio without Ratnagiri: before October 2021 {min(rest(q) for q in ALL if q < z[0]):.2f} to {max(rest(q) for q in ALL if q < z[0]):.2f}; since {min(map(rest, z)):.2f} to {max(map(rest, z)):.2f}")
