"""Scores the frozen forecasts. Inputs: data/hebei.csv (output, kept local), wind.csv (index by month), data/longyuan.csv (kept local).
Fixed together with frozen_choices.json before any output figure was tabled. Usage: score.py [outfile]"""
import csv, datetime as dt, json, math, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent
FC = json.load(open(H / 'frozen_choices.json', encoding='utf-8'))
def rd(f): return list(csv.DictReader(open(H / f, encoding='utf-8')))
D = dt.date.fromisoformat
def mi(p): y, m = p.split('-'); return int(y) * 12 + int(m) - 1
def pm(i): return f'{i // 12}-{i % 12 + 1:02d}'
hb = rd('data/hebei.csv')
O = {mi(r['period']): float(r['mwh']) for r in hb if r['kind'] in ('month', 'derived')}
P = {mi(r['period']): D(r['notice_date']) for r in hb if r['kind'] in ('month', 'derived')}
W = {mi(r['month']): float(r['index']) for r in rd('wind.csv')}
WB = {mi(r['month']): float(r['box']) for r in rd('wind.csv')}
LY = {mi(r['period']): r for r in rd('data/longyuan.csv')}
CAP = {int(k): v for k, v in FC['group_wind_capacity_mw'].items()}; CAPD = {int(k): D(v) for k, v in FC['annual_report_dates'].items()}
FIRST, LAST = mi(FC['first_counted']), mi(FC['last_counted'])
def cutoff(m): return P[m] - dt.timedelta(days=FC['cutoff_days_before_notice'])
def have(i, c): return i in O and P[i] <= c
# ---- forms that use the wind
def wind(m, k, c, n=3, w=W, years=1, adj=True):
    v = []
    for y in range(1, years + 1):
        i = m - 12 * y
        if not have(i, c): return None
        if n:                                    # growth since the same months y years back, corrected for wind
            a = b = 0
            for j in range(1, n + 1):
                q, r = m - j, m - j - 12 * y
                if have(q, c) and have(r, c): a += O[q]; b += O[r] * ((w[q] / w[r]) ** k if adj else 1)
            if not b: return None
            g = a / b
        else: g = 1
        v.append(O[i] * (w[m] / w[i]) ** k * g)
    return st.mean(v)
KS = [x * 0.05 for x in range(0, 81)]
def learn(m, form):
    """the exponent, 0 to 4, that would have missed least (squared log error) in earlier months already in print"""
    c = cutoff(m); T = [t for t in O if t < m and P[t] <= c and all(t - j in O for j in (1, 2, 3, 12, 13, 14, 15)) and t - 15 >= mi(FC['first_month'])]
    T = [t for t in T if form(t, 1, cutoff(t))]
    best = min(KS, key=lambda k: sum((math.log(O[t] / form(t, k, cutoff(t)))) ** 2 for t in T))
    return best, len(T)
FORMS = {
 'MAIN': lambda m, k, c: wind(m, k, c),
 'side: exponent 1.5': None,
 'side: two years as base': lambda m, k, c: wind(m, k, c, years=2),
 'side: growth of 12 months': lambda m, k, c: wind(m, k, c, n=12),
 'B: no growth step': lambda m, k, c: wind(m, k, c, n=0),
 'B: exponent 1': None,
 'B: growth not corrected for wind': lambda m, k, c: wind(m, k, c, adj=False),
 'B: plain box, no farm weights': lambda m, k, c: wind(m, k, c, w=WB),
}
FIXK = {'side: exponent 1.5': 1.5, 'B: exponent 1': 1.0}
# ---- forecasts without wind
def S(m, n, c): return sum(O[m - j] for j in range(1, n + 1)) if all(have(m - j, c) for j in range(1, n + 1)) else None
def rivals(m):
    c = cutoff(m); o = lambda i: O[i] if have(i, c) else None; R = {}
    def put(n, f):
        try: R[n] = f()
        except TypeError: R[n] = None
    g = lambda n, y=1: S(m, n, c) / S(m - 12 * y, n, c)
    y = lambda i: o(m - 12 * i)
    put('same month last year', lambda: y(1) * 1.0)
    for n in (1, 3, 6, 12): put(f'last year x growth of last {n}', lambda n=n: y(1) * g(n))
    yr = max(a for a in CAPD if CAPD[a] <= c); put('last year x printed farm size growth', lambda: y(1) * CAP[yr] / CAP[yr - 1])
    put('average of 2 years', lambda: (y(1) + y(2)) / 2); put('average of 3 years', lambda: (y(1) + y(2) + y(3)) / 3)
    put('average of 2 years x growth of last 3', lambda: (y(1) * g(3) + y(2) * g(3, 2)) / 2)
    put('average of 3 years x growth of last 3', lambda: (y(1) * g(3) + y(2) * g(3, 2) + y(3) * g(3, 3)) / 3)
    put('average of 2 years x growth of last 12', lambda: (y(1) * g(12) + y(2) * (S(m, 12, c) / S(m - 24, 12, c))) / 2)
    put('last month x usual season, 2 years', lambda: o(m - 1) * (y(1) / o(m - 13) + y(2) / o(m - 25)) / 2)
    put('last month x usual season, 3 years', lambda: o(m - 1) * (y(1) / o(m - 13) + y(2) / o(m - 25) + y(3) / o(m - 37)) / 3)
    for n in (1, 3, 4, 6, 12): put(f'average of last {n}', lambda n=n: S(m, n, c) / n)
    put('half last year, half last month', lambda: (y(1) + o(m - 1)) / 2)
    put('half last year x growth of 12, half average of 2 years x growth of 12', lambda: (R['last year x growth of last 12'] + R['average of 2 years x growth of last 12']) / 2)
    put('half last year x growth of 3, half average of 2 years', lambda: (R['last year x growth of last 3'] + R['average of 2 years']) / 2)
    L = LY.get(m); ok = L and D(L['notice_date']) <= c
    lg = float(L['hebei_mwh']) / float(L['hebei_yearago']) if ok else None
    put('Longyuan Hebei growth if in print, else last year', lambda: y(1) * (lg or 1))
    put('Longyuan Hebei growth if in print, else last year x growth of 12', lambda: y(1) * lg if lg else R['last year x growth of last 12'])
    put('Longyuan Hebei growth if in print, else average of 2 years x growth of 12', lambda: y(1) * lg if lg else R['average of 2 years x growth of last 12'])
    ex = 1
    if ok and m % 12:
        n = m % 12; a = (float(L['hebei_ytd']) - float(L['hebei_mwh'])) / (float(L['hebei_ytd_yearago']) - float(L['hebei_yearago'])); ex = g(n) / a
    put('Longyuan Hebei growth x our extra growth this year, else average of 2 years x growth of 12', lambda: y(1) * lg * ex if lg else R['average of 2 years x growth of last 12'])
    return R, bool(ok)
if __name__ == '__main__':
    out = []; pr = lambda *a: (print(*a), out.append(' '.join(str(x) for x in a)))
    M = list(range(FIRST, LAST + 1)); F = {n: {} for n in FORMS}; K = {}; RV = {}; LO = {}
    for m in M:
        c = cutoff(m)
        for n, f in FORMS.items():
            if n in FIXK: F[n][m] = wind(m, FIXK[n], c)
            else:
                k, nt = learn(m, f); F[n][m] = f(m, k, c)
                if n == 'MAIN': K[m] = (k, nt)
        r, LO[m] = rivals(m)
        for n, v in r.items(): RV.setdefault(n, {})[m] = v
    full = {n: v for n, v in RV.items() if all(v[m] for m in M)}
    pr('counted months', len(M), '| rivals left out because a month is missing:', [n for n in RV if n not in full])
    miss = lambda f, ms: 100 * st.mean(abs(f[m] - O[m]) / O[m] for m in ms); won = lambda a, b, ms: sum(abs(a[m] - O[m]) < abs(b[m] - O[m]) for m in ms)
    hard = min(full, key=lambda n: miss(full[n], M)); main = F['MAIN']; HB = full[hard]
    def grade(a, b, ms):
        w, n = won(a, b, ms), len(ms); l8 = ms[-8:]; A, B = miss(a, ms), miss(b, ms)
        if n < 12: return 'too few'
        return 'worth building' if w >= .7 * n and won(a, b, l8) >= 5 and A < B else 'caution' if A <= .9 * B and w >= .5 * n else 'skip'
    pr('GRADE A:', grade(main, HB, M), '| hardest:', hard, '| won', won(main, HB, M), 'of', len(M), '| miss %.2f v %.2f' % (miss(main, M), miss(HB, M)), '| last 8 won', won(main, HB, M[-8:]), 'miss %.2f v %.2f' % (miss(main, M[-8:]), miss(HB, M[-8:])))
    pr('\nEvery forecast without wind: miss %, main won against it, last 8 miss')
    for n in sorted(full, key=lambda n: miss(full[n], M)): pr('  %-95s %6.2f  %2d  %6.2f' % (n, miss(full[n], M), won(main, full[n], M), miss(full[n], M[-8:])))
    pr('\nForms with wind: miss %, won v hardest, last 8 miss, last 8 won, main won against it')
    for n in F: pr('  %-40s %6.2f  %2d  %6.2f  %d  %2d' % (n, miss(F[n], M), won(F[n], HB, M), miss(F[n], M[-8:]), won(F[n], HB, M[-8:]), won(main, F[n], M)))
    hb_ = min((n for n in F if n[0] == 'B'), key=lambda n: miss(F[n], M)); pr('GRADE B:', grade(main, F[hb_], M), 'against', hb_, won(main, F[hb_], M))
    pr('\nViews')
    for t, ms in [('without quarter-end months', [m for m in M if m % 3 != 2]), ('quarter-end months only', [m for m in M if m % 3 == 2]), ('Longyuan in print', [m for m in M if LO[m]]), ('Longyuan not in print', [m for m in M if not LO[m]])] + [(str(y), [m for m in M if m // 12 == y]) for y in (2024, 2025, 2026)]:
        pr('  %-30s n %2d won %2d miss %.2f v %.2f %s' % (t, len(ms), won(main, HB, ms), miss(main, ms), miss(HB, ms), grade(main, HB, ms)))
    pr('  direction v last year:', sum((main[m] > O[m - 12]) == (O[m] > O[m - 12]) for m in M), 'of', len(M))
    one = [(grade(main, HB, [x for x in M if x != m]), pm(m)) for m in M]; pr('  leave one month out, grades:', {g: sum(a == g for a, _ in one) for g in {a for a, _ in one}})
    pr('\nmonth  notice  exponent(months learned from)  main error %  hardest error %  won')
    for m in M: pr(' ', pm(m), P[m], '%.2f(%d)' % K[m], '%+.1f' % (100 * (main[m] / O[m] - 1)), '%+.1f' % (100 * (HB[m] / O[m] - 1)), 'W' if won(main, HB, [m]) else '-', 'L' if LO[m] else '')
    # ---- old quarters, beside the verdict
    Q = {mi(r['period']): r for r in hb if r['kind'] == 'quarter' and r['period'] < '2020'}; qo = {i: float(r['mwh']) for i, r in Q.items()}
    for i, r in list(Q.items()):
        if i - 12 not in qo: qo[i - 12] = float(r['mwh']) / (1 + float(r['yoy']) / 100)      # 2016 quarters: from the growth printed in 2017
    w = {i: st.mean(W[i - j] for j in range(3)) for i in qo}; k = 1.5; T = [i for i in sorted(Q) if i - 15 in qo]
    fm = {i: qo[i - 12] * (w[i] / w[i - 12]) ** k * qo[i - 3] / (qo[i - 15] * (w[i - 3] / w[i - 15]) ** k) for i in T}
    rq = {'last year': {i: qo[i - 12] for i in T}, 'last year x latest growth': {i: qo[i - 12] * qo[i - 3] / qo[i - 15] for i in T}, 'last quarter': {i: qo[i - 3] for i in T}, 'half and half': {i: (qo[i - 12] + qo[i - 3]) / 2 for i in T}}
    ms = lambda f, t=T: 100 * st.mean(abs(f[i] / qo[i] - 1) for i in t)
    pr('\nOld quarters, exponent fixed at 1.5:', len(T), 'miss %.2f' % ms(fm))
    for n, f in rq.items(): pr('  %-28s miss %.2f  won %d' % (n, ms(f), sum(abs(fm[i] - qo[i]) < abs(f[i] - qo[i]) for i in T)))
    if len(sys.argv) > 1: open(H / sys.argv[1], 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
