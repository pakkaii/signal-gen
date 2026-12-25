"""Independent review of studies/c_meridian. Own code; nothing is taken from score.py except for the final comparison.
Reads data/lines.csv (local), margin.csv, guidance.csv, periods.csv, out_first.txt. Prints misses, counts and dates only, never the monthly table.
Optional argument: a local text file with the 23 weekly 'Electricity Authority reported margin' totals charted in the December 2024 report."""
import csv, datetime as dt, statistics as st, sys, itertools
D = dt.date.fromisoformat
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8')))
T = {}                                    # (span, year, own report?) -> row
for r in rd('data/lines.csv'):
    T[int(r['span']), int(r['year']), not r['report'].endswith('c')] = {k: (float(v) if v and k not in ('report', 'printed') else v) for k, v in r.items()}
mar = {}
for r in rd('margin.csv'): mar.setdefault(r['period'], []).append((r['kind'] != 'first print', D(r['printed']), float(r['margin_nzd_m'])))
known = lambda p, d: next((m for k, w, m in sorted(mar.get(p, [])) if w < d), None)
rep = {p: next((w, m) for k, w, m in sorted(v)) for p, v in mar.items() if not sorted(v)[0][0]}

def value(r, plain, hedges=True, extras=True):
    """NZ$ m of a cumulative column; plain = the treatment used where the 2014/15 table lacks lines"""
    whs = r['nzas'] + r['deriv']
    inc = r['ret'] * r['ret_p'] + whs * r['whs_p'] + r['gen'] * r['gen_p']
    if r['cost_retail'] != '':
        cost = r['ret_supply'] * r['cost_retail'] + r['nzas'] * r['cost_whs'] + r['deriv'] * r['cost_fin']
        if r['bess'] != '' and r['cost_bess'] != '': cost += r['bess'] * r['cost_bess']
    else: cost = r['cost_all'] * (r['ret'] + whs if plain else r['supply'])
    h = r['acq'] * ((r['gen_p'] if plain else r['acq_spot']) - r['acq_cost']) if hedges else 0
    x = ((0 if plain else r['closeouts']) + (r['dr'] or 0)) if extras else 0
    return (inc - cost + h) / 1000 + x
funcs = {'S': lambda r, pl: value(r, pl), 'nohedge': lambda r, pl: value(r, pl, False, False), 'noextra': lambda r, pl: value(r, pl, True, False),
         'rev': lambda r, pl: r['gen'] * r['gen_p'] / 1000, 'gen': lambda r, pl: r['gen'],
         'sales': lambda r, pl: (r['ret'] * r['ret_p'] + (r['nzas'] + r['deriv']) * r['whs_p']) / 1000}
def pick(span, year, d, plain):
    for own in (True, False):
        r = T.get((span, year, own))
        if r and D(r['printed']) < d and (plain or r['acq_spot'] != ''): return r
def tab(p, d, plain, f):
    y = int(p[:4]); a = pick(6, y, d, plain)
    if a is None: return None
    if p[4:] == 'H1': return funcs[f](a, plain)
    b = pick(12, y, d, plain); return None if b is None else funcs[f](b, plain) - funcs[f](a, plain)
idx = lambda p: int(p[:4]) * 2 + (p[4:] == 'H2'); nam = lambda i: f'{i // 2}H{i % 2 + 1}'

F = {}
for p in sorted(rep):
    own = T.get((6 if p[4:] == 'H1' else 12, int(p[:4]), True))
    if not own: continue
    d = D(own['printed']) + dt.timedelta(1); plain = p == '2015H2'; i = idx(p); f = {}; S = tab(p, d, plain, 'S')
    if S is None: continue
    past = [nam(j) for j in range(i - 1, i - 8, -1) if known(nam(j), d) is not None]
    if not past: continue
    last, ya = past[0], nam(i - 2); K = lambda q: known(q, d); t = lambda q, k: tab(q, d, plain, k)
    base = next((q for q in past if t(q, 'S') is not None), None)
    if not base or K(ya) is None: continue
    f['MAIN'] = K(base) + S - t(base, 'S'); f['S2'] = K(base) * S / t(base, 'S'); f['S3'] = S
    if t(ya, 'S') is not None: f['S1'] = K(ya) + S - t(ya, 'S')
    f['last_half'], f['year_ago'] = K(last), K(ya)
    if K(nam(idx(last) - 2)): f['year_ago_x_growth'] = K(ya) * K(last) / K(nam(idx(last) - 2))
    if K(nam(i - 4)): f['avg_two_years'] = (K(ya) + K(nam(i - 4))) / 2
    g = lambda q, k: tab(q, d, True, k); now = lambda k: tab(p, d, plain, k)
    if g(last, 'rev'): f['generation_revenue'] = now('rev') * K(last) / g(last, 'rev')
    if g(ya, 'rev'): f['generation_revenue_year_ago'] = now('rev') * K(ya) / g(ya, 'rev'); f['generation_volume'] = K(ya) * now('gen') / g(ya, 'gen')
    for r in rd('guidance.csv'):
        if r['period'] == p and D(r['printed']) < d: f['guidance'] = float(r['rival_margin_nzd_m'])
    # added by the reviewer, after the score
    f['ADD plain sum, no hedges or extras'] = now('nohedge'); f['ADD plain sum, no close-outs or demand response'] = now('noextra')
    f['ADD the no-hedge sum x latest ratio'] = K(base) * now('nohedge') / t(base, 'nohedge')
    f['ADD customer sales x latest ratio'] = K(base) * now('sales') / t(base, 'sales')
    if t(ya, 'S') is not None: f['ADD year ago x growth in plain sum'] = K(ya) * S / t(ya, 'S')
    f['ADD average of last half and year ago'] = (K(last) + K(ya)) / 2
    F[p] = (d, rep[p][0], rep[p][1], {k: v for k, v in f.items() if v is not None}, base)
    assert known(base, d) and rep[p][0] > d

m = lambda p, k: abs(F[p][3][k] / F[p][2] - 1) * 100
yr = lambda p: int(p[:4]) - (p[4:] == 'H1')
C = [p for p in F if not 2020 <= yr(p) <= 2023 and p != '2025H1']; L8 = C[-8:]
won = lambda ps, k, u='MAIN': sum(m(p, u) < m(p, k) for p in ps); av = lambda ps, k: st.mean(m(p, k) for p in ps)
def verdict(n, w, w8, a, b):
    if n < 12: return 'too few'
    if w / n >= .7 and w8 >= 5 and a < b: return 'worth building'
    return 'caution' if a <= .9 * b and w / n >= .5 else 'skip'

print('1. REBUILD')
import score
gap = n = 0
for p in F:
    s = score.F[p]
    for k, v in F[p][3].items():
        if k in s: n += 1; gap = max(gap, abs(v - s[k]))
print(f'   forecasts and rivals rebuilt: {n}, largest gap NZ$ {gap:.6f}m; halves {len(F)} against {len(score.F)}; counted lists equal: {C == score.counted}')
bad = n = 0
for r in rd('periods.csv'):
    p = r['period']
    for k, v in r.items():
        if k.endswith('_miss_pct') and v != '': n += 1; bad += abs((F[p][3][k[:-9]] / F[p][2] - 1) * 100 - float(v)) > .0501
    n += 3; bad += (str(F[p][0]) != r['forecast_date']) + (str(F[p][1]) != r['results_date']) + ((F[p][1] - F[p][0]).days != int(r['lead_days']))
print(f'   values in periods.csv checked: {n}, different: {bad}')
ld = [(F[p][1] - F[p][0]).days for p in C]; print('   lead: middle', st.median(ld), 'shortest', min(ld), 'longest', max(ld))
print('   every base margin and table column was printed before its forecast date (checked in code)')

x = {}
for (sp, y, own), r in T.items():
    q = T.get((sp, y, False))
    if own and q: pl = r['acq_spot'] == ''; x[f"{y}, {sp} months"] = 100 * (value(q, pl) / value(r, pl) - 1)
print('   our table total with the columns reprinted a year later, change in %:', {k: round(v, 2) for k, v in x.items() if abs(v) > .1}, '; all others within 0.1')
cells = sum(1 for r in rd('data/lines.csv') for k, v in r.items() if v and k not in ('report', 'printed', 'span', 'year')); print('   table cells read against the page images by eye:', cells)

print('\n2. RIVALS, 14 counted halves (won = formula closer)')
for k in F[C[-1]][3]:
    if k in ('MAIN', 'S1'): continue
    ps = [p for p in C if k in F[p][3]]; a, b = av(ps, 'MAIN'), av(ps, k)
    print(f'   {k:48s} n={len(ps):2d} miss {b:6.2f}%  formula {a:.2f}%  won {won(ps, k):2d}, last 8 {won(ps[-8:], k)}  smaller by {100 * (1 - a / b):5.1f}%  -> {verdict(len(ps), won(ps, k), won(ps[-8:], k), a, b)}')
print('   the plain sum itself against last half:', won(C, 'last_half', 'S3'), 'of 14, last 8', won(L8, 'last_half', 'S3'), f"{av(C, 'S3'):.2f}% v {av(C, 'last_half'):.2f}% ->", verdict(14, won(C, 'last_half', 'S3'), won(L8, 'last_half', 'S3'), av(C, 'S3'), av(C, 'last_half')))
for nme, ps in (('to 2019', [p for p in C if yr(p) < 2020]), ('2024 on', [p for p in C if yr(p) > 2023]), ('2020 to 2023', [p for p in F if 2020 <= yr(p) <= 2023]), ('all 23', list(F))):
    print(f"   formula against plain sum, {nme}: won {won(ps, 'S3')} of {len(ps)}, {av(ps, 'MAIN'):.2f}% v {av(ps, 'S3'):.2f}%")
d_ = [(F[p][3]['S3'] / F[p][2] - 1) * 100 for p in F]; print(f'   plain sum too high in {sum(x > 0 for x in d_)} of {len(d_)} halves, average {st.mean(d_):+.2f}%')
d_ = [(F[p][3]['MAIN'] / F[p][2] - 1) * 100 for p in C]; print(f'   formula too high in {sum(x > 0 for x in d_)} of 14, average {st.mean(d_):+.2f}%')

print('\n3. HOW FIRM')
G = lambda p: 'guidance' if 'guidance' in F[p][3] and m(p, 'guidance') < m(p, 'last_half') else 'last_half'
wg = lambda ps: sum(m(p, 'MAIN') < m(p, G(p)) for p in ps)
def line(t, ps, comp=False):
    w = wg(ps) if comp else won(ps, 'last_half'); w8 = wg(ps[-8:]) if comp else won(ps[-8:], 'last_half'); b = st.mean(m(p, G(p)) if comp else m(p, 'last_half') for p in ps)
    print(f"   {t:58s} {w} of {len(ps)}, last 8: {w8}, {av(ps, 'MAIN'):.2f}% v {b:.2f}% -> {verdict(len(ps), w, w8, av(ps, 'MAIN'), b)}")
    return w, w8
for comp in (False, True):
    w, w8 = line('all counted' + (', 2013 prospectus put in' if comp else ''), C, comp)
    print('      losses:', [p for p in C if m(p, 'MAIN') >= m(p, G(p) if comp else 'last_half')], ' wins that must flip to lose the pass:', next(j for j in range(15) if (w - j) / 14 < .7 or w8 - j < 5))
line('last 8 only (information)', L8)
for t, x in (('without July to December 2025 (seen, also most influential)', {'2026H1'}), ('without January to June 2015 (stand-ins)', {'2015H2'}), ('without the next most influential, January to June 2025', {'2025H2'}), ('without all three halves after July 2024', {'2025H2', '2026H1', '2026H2'})):
    line(t, [p for p in C if p not in x]); line(t + ', prospectus in', [p for p in C if p not in x], True)
line('with July to December 2024 added', [p for p in F if p in C or p == '2025H1'])
U = [p for p in C if p != '2026H1']; print('   last 8 without the seen half:', won(U[-8:], 'last_half'), 'of 8;  last 8 by the calendar:', won(list(F)[-8:], 'last_half'), 'of 8, two of them seen beforehand')
print('   narrowest wins, points:', sorted((round(m(p, 'last_half') - m(p, 'MAIN'), 2), p) for p in C if m(p, 'last_half') > m(p, 'MAIN'))[:4])
for b in (-3, -2, -1, -.5, .5, 1, 2, 3):
    e = [abs(F[p][3]['MAIN'] * (1 + b / 100) / F[p][2] - 1) * 100 for p in C]; w = [x < m(p, G(p)) for x, p in zip(e, C)]
    print(f'   forecast moved {b:+}%: {sum(w)} of 14, last 8 {sum(w[-8:])} (prospectus in)')
later = ['2025H2', '2026H1', '2026H2']
print("   if the regulator's weekly figure had been closer in j of the three later halves (prospectus in):", {j: verdict(14, wg(C) - j, wg(L8) - j, 1, 2) for j in range(4)}, ' without the prospectus:', {j: verdict(14, won(C, 'last_half') - j, won(L8, 'last_half') - j, 1, 2) for j in range(4)})
if len(sys.argv) > 1:
    w = [float(x) for x in open(sys.argv[1]).read().split()]; a = F['2025H1'][2]; dl = 184 - 7 * len(w)
    for nme, v in (('at the last four weeks\' pace', sum(w) + dl / 7 * st.mean(w[-4:])), ('at the average pace', sum(w) + dl / 7 * st.mean(w))):
        print(f"   regulator's {len(w)} weeks to 8 December 2024, extended {nme}: {100 * (v / a - 1):+.1f}% from the reported margin (formula {(F['2025H1'][3]['MAIN'] / a - 1) * 100:+.1f}%)")

print('\n4. WHAT THE COMMITTED FILES GIVE AWAY (periods.csv with margin.csv)')
P = {r['period']: r for r in rd('periods.csv')}; e1, e2, e3 = [], [], []
for p, r in P.items():
    d = F[p][0]; q = nam(idx(p) - 2); pl = p == '2015H2'; M = float(r['reported_nzd_m']); fc = lambda k: M * (1 + float(r[k + '_miss_pct']) / 100)
    if r['generation_volume_miss_pct']: e1.append(abs(fc('generation_volume') / known(q, d) - tab(p, d, pl, 'gen') / tab(q, d, True, 'gen')) * 100)
    if r['generation_revenue_year_ago_miss_pct']: e2.append(abs(fc('generation_revenue_year_ago') / known(q, d) - tab(p, d, pl, 'rev') / tab(q, d, True, 'rev')) * 100)
    e3.append(abs(fc('S3') / tab(p, d, pl, 'S') - 1) * 100)
print(f'   yearly growth in generation volume per half: recovered in {len(e1)} halves, within {max(e1):.2f} points')
print(f'   yearly growth in generation revenue (hence in average price): recovered in {len(e2)} halves, within {max(e2):.2f} points')
print(f'   our own total of the table per half: within {max(e3):.2f}%. No single line of the table and no month can be worked back.')
