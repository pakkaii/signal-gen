"""Independent review of the American Airlines fuel price backtest. Written from the two frozen JSON files; imports nothing from score.py.
periods.csv is read only at the end, to compare. Run from the repo root. No web requests."""
import csv, datetime as dt, itertools, pathlib, statistics as st
import xlrd
H = pathlib.Path(__file__).resolve().parent
D8 = dt.date.fromisoformat
def rd(f):
    with open(H / f, encoding='utf8') as h: return list(csv.DictReader(h))
def idx(q): return int(q[:4]) * 4 + int(q[5]) - 1
def name(i): return f'{i // 4}Q{i % 4 + 1}'
def months(i): return [(i // 4, i % 4 * 3 + k) for k in (1, 2, 3)]
def qend(i):
    y, m = months(i)[2]; return (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(1))
mkey = lambda s: (int(s[:4]), int(s[5:7]))
REP = {idx(r['quarter']): float(r['value']) for r in rd('reported.csv')}
REL = {idx(r['quarter']): D8(r['release_date']) for r in rd('reported.csv')}
Y17 = {idx(r['quarter']) - 4: float(r['year_ago_printed']) for r in rd('reported.csv') if r['quarter'].startswith('2018')}
IND = {mkey(r['month']): float(r['cost_m']) / float(r['gal_m']) for r in rd('industry_monthly.csv')}
IPPG = {mkey(r['month']): float(r['ppg']) for r in rd('industry_monthly.csv')}
GAL = {mkey(r['month']): float(r['tot_gal_m']) for r in rd('bts_aa_monthly.csv')}
wb = xlrd.open_workbook(str(H.parent / 'f_refiners/data/eia/EER_EPD2DXL0_PF4_RGC_DPGd.xls')); sh = wb.sheet_by_index(1)
DAY = sorted((xlrd.xldate_as_datetime(sh.cell_value(r, 0), wb.datemode).date(), sh.cell_value(r, 1)) for r in range(3, sh.nrows)
             if isinstance(sh.cell_value(r, 1), float) and isinstance(sh.cell_value(r, 0), float))
DM = {k: st.mean(p for _, p in g) for k, g in itertools.groupby(DAY, key=lambda x: (x[0].year, x[0].month))}
GD = [(idx(r['quarter']), D8(r['given_on']), (float(r['low']) + float(r['high'])) / 2) for r in rd('guidance.csv')]
def w(vals, i):
    g = [GAL[(y - 1, m)] for y, m in months(i)]; return sum(a * b for a, b in zip(vals, g)) / sum(g)
def spread(i, fd, n=4, I=IND):
    ks = [k for k in range(i - n, i) if k in REP and REL[k] <= fd]; return st.mean(REP[k] - w([I[m] for m in months(k)], k) for k in ks)
def main(i, fd, I=IND):
    a, b, c = months(i); return w([I[a], I[b], I[b] + DM[c] - DM[b]], i) + spread(i, fd, I=I)
def month1(i, fd, I=IND):
    a, b, c = months(i); return w([I[a], I[a] + DM[b] - DM[a], I[a] + DM[c] - DM[a]], i) + spread(i, fd, I=I)
def hist(k, fd): return REP[k] if k in REP and REL[k] <= fd else Y17.get(k)
def simple(i, fd):
    l, y, y1 = hist(i - 1, fd), hist(i - 4, fd), hist(i - 5, fd); return dict(S_last=l, S_yearago=y, S_growth=y * l / y1 if y1 else None)
def guid(i, fd):
    z = sorted((d, v) for q, d, v in GD if q == i and d <= fd); return z[-1] if z else None
Q = list(range(idx('2018Q2'), idx('2026Q3') + 1)); OUT = [i for i in Q if not 2020 <= i // 4 <= 2023]; L8 = Q[-8:]
FD = {i: qend(i) + dt.timedelta(8) for i in Q}
e = lambda i, f: abs(f - REP[i]) / REP[i] * 100
pre = [i for i in OUT if i not in L8 and None not in simple(i, FD[i]).values()]
hm = {s: st.mean(e(i, simple(i, FD[i])[s]) for i in pre) for s in ('S_last', 'S_yearago', 'S_growth')}; HARD = min(hm, key=hm.get)
def bar(i, fd=None):
    fd = fd or FD[i]; g = guid(i, fd); return g[1] if g else simple(i, fd)[HARD]
F = {i: main(i, FD[i]) for i in Q}; BAR = {i: bar(i) for i in Q}
def verdict(f, b, lab, qs=OUT, lead=None):
    ok = lambda i: e(i, f[i]) < e(i, b[i]) - 1e-9 and (lead or {}).get(i, 1) > 0
    n = sum(map(ok, qs)); l = [i for i in qs if i in L8]; n8 = sum(map(ok, l)); a = st.mean(e(i, f[i]) for i in qs); c = st.mean(e(i, b[i]) for i in qs)
    v = 'pass' if n / len(qs) >= .7 and len(qs) >= 12 and n8 >= 5 and a < c else 'caution' if a <= .9 * c and n / len(qs) >= .5 else 'skip'
    print(f'{lab:74} {n:>2}/{len(qs)} last8 {n8}/{len(l)} miss {a:.2f} v {c:.2f} ({(a / c - 1) * 100:+.0f}%) -> {v}'); return v
print('1 REBUILD. hardest simple:', HARD, {k: round(v, 2) for k, v in hm.items()}, 'on', len(pre))
verdict(F, BAR, 'main form v bar', lead={i: (REL[i] - FD[i]).days for i in Q})
old = {idx(r['q']): r for r in rd('periods.csv')}
print('  largest gap to periods.csv: form %.5f, month1 %.5f, bar %.5f' % (max(abs(F[i] - float(old[i]['form'])) for i in Q),
      max(abs(month1(i, FD[i]) - float(old[i]['a_month1'])) for i in Q), max(abs(BAR[i] - float(old[i]['bar'])) for i in Q)))
print('  last diesel day on file', DAY[-1][0], '; wins:', [name(i) for i in OUT if e(i, F[i]) < e(i, BAR[i])])

# 2 TIMING. Dates read in search-result text on 22 Dec 2026 (sources in review1.md); None = not found. Values: price printed for month 1, month 2 at that release.
T = {'2018Q2': (None, 2.08, 2.19), '2018Q3': ('2018-10-04', 2.20, 2.20), '2018Q4': ('2019-02-04', 2.35, None), '2019Q1': ('2019-04-03', 1.91, 1.98),
     '2019Q2': ('2019-07-10', 2.06, 2.11), '2019Q3': ('2019-10-03', 1.98, 1.94), '2019Q4': (None, 1.97, 1.99), '2024Q1': ('2024-04-08', 2.70, 2.83),
     '2024Q2': ('2024-07-09', 2.75, 2.65), '2024Q3': ('2024-10-07', 2.58, 2.47), '2024Q4': ('2025-01-13', 2.29, 2.31), '2025Q1': ('2025-04-07', 2.42, 2.45),
     '2025Q2': ('2025-07-08', 2.31, 2.21), '2025Q3': ('2025-10-03', 2.34, 2.30), '2025Q4': ('2026-01-12', 2.34, 2.42), '2026Q1': ('2026-04-06', 2.35, 2.39),
     '2026Q2': ('2026-07-07', 4.11, 4.09), '2026Q3': ('2026-10-05', 3.40, 3.72)}
print('\n2 TIMING\nquarter  day-8 date  BTS out     days after q end  state      results     first print m1,m2 | file now m1,m2')
late, unk = [], []
for q, (d, p1, p2) in T.items():
    i = idx(q); a, b, _ = months(i); n = (D8(d) - qend(i)).days if d else None
    s = 'not found' if d is None else 'LATE' if D8(d) > FD[i] else 'on day 8' if D8(d) == FD[i] else 'in time'
    (late if s == 'LATE' else unk if d is None else []).append(i)
    print(f'{q}   {FD[i]}  {d or "-":10}  {n if n is not None else "-":>4}  {s:10} {REL[i]}  {p1} {p2} | {IPPG[a]:.2f} {IPPG[b]:.2f}')
M1 = {i: month1(i, FD[i]) for i in Q}
sub = lambda S: {i: M1[i] if i in S else F[i] for i in Q}
verdict(sub(late), BAR, 'late quarters use month 1 only: ' + ' '.join(map(name, late)))
verdict(sub(late + unk), BAR, 'late and not-found quarters use month 1 only')
same = [i for i in OUT if T[name(i)][0] and D8(T[name(i)][0]) == FD[i]]
verdict(sub(late + unk + same), BAR, 'also those out on day 8 itself: ' + ' '.join(map(name, same)))
for i in late: print('   ', name(i), 'actual', REP[i], 'main %.3f month1 %.3f bar %.3f' % (F[i], M1[i], BAR[i]), '| win main', e(i, F[i]) < e(i, BAR[i]), 'month1', e(i, M1[i]) < e(i, BAR[i]))
k = sum(e(i, F[i]) < e(i, BAR[i]) and i not in late for i in OUT); k8 = sum(e(i, F[i]) < e(i, BAR[i]) and i not in late for i in L8)
print(f'    strict: a late quarter counts as no win: {k}/18, last 8 {k8}/8')
verdict(F, BAR, 'late quarters left out', [i for i in OUT if i not in late])
verdict(M1, BAR, 'month 1 only in every quarter')
fd14 = {i: qend(i) + dt.timedelta(14) for i in Q}
f14 = {i: M1[i] if i == idx('2018Q4') else F[i] for i in Q}
verdict(f14, {i: bar(i, fd14[i]) for i in Q}, 'exploratory: wait to day 14, bar = guidance known by then')
print('    lead at day 14, outside: min', min((REL[i] - fd14[i]).days for i in OUT))
I2 = dict(IND)
for q, (_, p1, p2) in T.items():
    a, b, _ = months(idx(q)); I2[a] = p1; I2[b] = p2 or I2[b]
def fp(i):
    a, b, c = months(i); return w([I2[a], I2[b], I2[b] + DM[c] - DM[b]], i) + spread(i, FD[i])
FP = {i: fp(i) for i in OUT}; verdict(FP, BAR, 'current-quarter months as first printed (2 decimals)')
verdict({i: M1[i] if i in late else FP[i] for i in OUT}, BAR, 'first print + late quarters month 1 only')

# Months whose first print differs from today's file, as seen in search text: Feb 2018 2.06 (now 2.03), Mar 2018 1.99 (now 1.96), Mar 2026 3.13 (now 3.17).
# They only enter through the spread. When BTS made the revisions is not known; this assumes after the forecast.
I3 = dict(I2); I3.update({(2018, 2): 2.06, (2018, 3): 1.99, (2026, 3): 3.13})
F3 = {i: main(i, FD[i], I3) for i in Q}; N1 = {i: month1(i, FD[i], I3) for i in Q}
print('    2018Q2 form %.3f -> %.3f with the first prints of Feb and Mar 2018 (actual 2.23, bar 2.205)' % (F[OUT[0]], F3[OUT[0]]))
verdict(F3, BAR, 'first prints also in the spread (Feb, Mar 2018; Mar 2026)')
verdict({i: N1[i] if i in late else F3[i] for i in Q}, BAR, '  the same + late quarters month 1 only')
verdict({i: N1[i] if i in late + unk else F3[i] for i in Q}, BAR, '  the same + late and not-found quarters month 1 only')

# 4 FRESHER BENCHMARK (exploratory)
def dq(i):
    ms = months(i); return st.mean(p for d, p in DAY if (d.year, d.month) in ms)
def fresh(i, full=True):
    g = guid(i, FD[i])
    if g is None: return None
    base = st.mean(p for d, p in [x for x in DAY if x[0] < g[0]][-5:]); return g[1] + dq(i) - base
FR = {i: fresh(i) for i in Q}; GQ = [i for i in OUT if FR[i] is not None]
print('\n4 EXPLORATORY: guidance midpoint moved by diesel since the 5 trading days before it')
verdict(FR, BAR, 'freshened guidance v plain guidance', GQ); verdict(F, FR, 'main form v freshened guidance', GQ)
verdict(sub(late), FR, 'main form (late quarters month 1) v freshened guidance', GQ)
B2 = {i: FR[i] if FR[i] is not None else BAR[i] for i in Q}; verdict(F, B2, 'main form v freshened guidance, else last quarter')
b = {i: hist(i - 1, FD[i]) + dq(i) - dq(i - 1) for i in Q}
verdict(F, {i: FR[i] if FR[i] is not None else b[i] for i in Q}, 'main form v freshened guidance, else last quarter + diesel change')
def fresh2(i):
    """Same idea, but days already past at the guidance date are left alone: only the rest of the quarter is moved."""
    g = guid(i, FD[i])
    if g is None: return None
    base = st.mean(p for d, p in [x for x in DAY if x[0] < g[0]][-5:]); ms = months(i); q = [(d, p) for d, p in DAY if (d.year, d.month) in ms]
    return g[1] + sum(p - base for d, p in q if d >= g[0]) / len(q)
R2 = {i: fresh2(i) for i in Q}
verdict(R2, BAR, 'better version (moves only days after the guidance) v plain guidance', GQ); verdict(F, R2, 'main form v better version', GQ)
verdict(sub(late), R2, 'main form (late quarters month 1) v better version', GQ)
verdict(F, {i: R2[i] if R2[i] is not None else BAR[i] for i in Q}, 'main form v better version, else last quarter')
verdict(F, {i: R2[i] if R2[i] is not None else b[i] for i in Q}, 'main form v better version, else last quarter + diesel change')
verdict(sub(late), {i: R2[i] if R2[i] is not None else b[i] for i in Q}, '  the same with late quarters month 1')
for i in GQ: print('   ', name(i), REP[i], 'form %.3f guid %.3f fresh %.3f better %.3f' % (F[i], BAR[i], FR[i], R2[i]))

# 5 FRAGILITY
print('\n5 FRAGILITY')
mg = {i: e(i, BAR[i]) - e(i, F[i]) for i in OUT}
print('  margins, points:', {name(i): round(v, 2) for i, v in sorted(mg.items(), key=lambda x: x[1])})
NG = [i for i in OUT if guid(i, FD[i]) is None]; print('  no-guidance quarters:', [name(i) for i in NG], 'wins', sum(mg[i] > 0 for i in NG))
verdict(F, BAR, 'guidance quarters only', GQ)
for ex in ('2026Q1', '2024Q3', '2025Q2'): verdict(F, BAR, 'without ' + ex, [i for i in OUT if name(i) != ex])
for q in ('2025Q1', '2025Q2', '2025Q3', '2025Q4'):
    i = idx(q); d = abs(F[i] - REP[i]); print(f'  {q}: a 2025 guidance midpoint within {d * 100:.1f} cents of {REP[i]} would beat or tie the form')
i4 = [idx(q) for q in ('2025Q1', '2025Q2', '2025Q3', '2025Q4')]
verdict(F, {i: b[i] if i in i4 else BAR[i] for i in Q}, 'what if: 2025 bar = last quarter + diesel change')
verdict(F, {i: REP[i] if i in i4 else BAR[i] for i in Q}, 'worst case: 2025 guidance had been exact')
rr = sorted(st.mean(e(i, F[i]) for i in OUT if i != x) / st.mean(e(i, BAR[i]) for i in OUT if i != x) for x in OUT)
print('  miss ratio (form / bar, caution needs 0.90 or less): all %.3f, drop-one range %.3f to %.3f' % (st.mean(e(i, F[i]) for i in OUT) / st.mean(e(i, BAR[i]) for i in OUT), rr[0], rr[-1]))
