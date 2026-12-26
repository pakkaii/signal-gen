"""Independent review, written from frozen_choices.json without importing score.py. Prints no output figure of any company.
Usage: data/venv/Scripts/python review.py   (needs eccodes for part 1; writes out_review.txt)"""
import calendar, csv, datetime as dt, itertools, json, math, pathlib, random, re, statistics as st, subprocess
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'; LD = H.parent / 'c_longyuan/data'
FC = json.load(open(H / 'frozen_choices.json', encoding='utf-8')); OUT = []
def pr(*a): s = ' '.join(str(x) for x in a); print(s); OUT.append(s)
def num(p): return int(p[:4]) * 12 + int(p[5:7]) - 1
def name(i): return f'{i // 12}-{i % 12 + 1:02d}'
def table(f): return list(csv.DictReader(open(f, encoding='utf-8')))
day = dt.date.fromisoformat

pr('1. INPUTS')
def layout(f): return subprocess.run(['pdftotext', '-layout', str(f), '-'], capture_output=True).stdout.decode('utf-8', 'replace').replace('\ufffd', '-')
def hebei(f):
    """first line starting with Hebei after the wind heading, all numbers on it"""
    on = False
    for l in layout(f).split('\n'):
        if re.match(r'\s*wind power', l, re.I) and re.search(r'\d{3}', l): on = True
        if on and re.match(r'\s*(Including:?|Among which:?|which:?)?\s*Hebei\b', l): return [float(x.replace(',', '')) for x in re.findall(r'\d[\d,]*\.?\d*', l)]
    return []
rows = table(D / 'hebei.csv'); idx = {i['period']: i for i in json.load(open(D / 'index.json', encoding='utf-8')) if i['kind'] != 'annual'}
ok = bad = 0; miss_ = []
raw = {r['period']: r for r in rows if r['kind'] != 'derived'}
for p, r in raw.items():
    v = hebei(D / idx[p]['file'])
    if v and abs(v[0] - float(r['mwh'])) < .01 and any(abs(x - float(r['ytd'])) < .01 for x in v): ok += 1
    elif v: bad += 1; miss_.append(p + ' differs')
    else: miss_.append(p)
pr('  notices read again with another page layout: same', ok, '| different', bad, '| my reader found no line:', [x for x in miss_])
O, P = {}, {}
for p, r in raw.items():
    if r['kind'] == 'month': O[num(p)], P[num(p)] = float(r['mwh']), day(r['notice_date'])
for p, r in raw.items():
    i = num(p)
    if r['kind'] == 'quarter' and p >= '2020-09': O[i] = float(r['mwh']) - O[i - 1] - O[i - 2]; P[i] = day(r['notice_date'])
pr('  quarter-end months by subtraction equal to the file:', sum(abs(O[num(r['period'])] - float(r['mwh'])) < .02 for r in rows if r['kind'] == 'derived'), 'of', sum(r['kind'] == 'derived' for r in rows))
pr('  notice date equals the date in the link:', sum(re.search(r'/(\d{4})/(\d\d)(\d\d)/', r['link']).groups() == tuple(r['notice_date'].split('-')) for r in raw.values()), 'of', len(raw))
W = {num(r['month']): float(r['index']) for r in table(H / 'wind.csv')}
try:
    import eccodes as e, numpy as np
    ms_ = {}
    for f in sorted((D / 'wind').glob('*.grb')):
        h = e.codes_new_from_message(f.read_bytes()); la, lo, v = (e.codes_get_array(h, k) for k in ('latitudes', 'longitudes', 'values')); e.codes_release(h)
        ms_[num(f.stem[:4] + '-' + f.stem[4:])] = {a: st.mean(float(v[np.hypot(la - y, lo - x).argmin()]) for y, x in s) for a, s in FC['areas'].items()}
    nor = {a: st.mean(d[a] for i, d in ms_.items() if 2016 <= i // 12 <= 2022) for a in FC['areas']}; tot = sum(FC['weights'].values())
    mine = {i: sum(FC['weights'][a] * d[a] / nor[a] for a in nor) / tot for i, d in ms_.items()}
    pr('  wind index built again from the saved map files: months', len(mine), '| largest difference %.6f' % max(abs(mine[i] - W[i]) for i in W), '| weights add to', tot, 'MW')
except ImportError: pr('  (eccodes not here: wind index not rebuilt)')

FIRST, LAST = num('2024-01'), num('2026-11'); M = list(range(FIRST, LAST + 1)); cut = {i: P[i] - dt.timedelta(days=5) for i in P}
def seen(i, m): return i in O and P[i] <= cut[m]
LY = {num(r['period']): r for r in table(D / 'longyuan.csv')}; IN = {m for m in M if m in LY and day(LY[m]['notice_date']) <= cut[m]}
pr('  Longyuan notice in print five days before Suntien:', len(IN), 'of 35')

def model(m, k, T, growth=3, years=1):
    """the frozen formula for month T of data in print at m's forecast date"""
    v = []
    for y in range(1, years + 1):
        g = 1
        if growth: g = sum(O[T - j] for j in range(1, growth + 1)) / sum(O[T - j - 12 * y] * (W[T - j] / W[T - j - 12 * y]) ** k for j in range(1, growth + 1))
        v.append(O[T - 12 * y] * (W[T] / W[T - 12 * y]) ** k * g)
    return st.mean(v)
def ours(**kw):
    f = {}
    for m in M:
        past = [t for t in range(num('2021-10') + (12 if kw.get('years') == 2 else 0), m) if seen(t, m)]
        k = min((i / 20 for i in range(81)), key=lambda k: sum(math.log(O[t] / model(t, k, t, **kw)) ** 2 for t in past)); f[m] = model(m, k, m, **kw)
    return f
off = lambda f, ms=M: 100 * st.mean(abs(f[m] / O[m] - 1) for m in ms)
won = lambda a, b, ms=M: sum(abs(a[m] - O[m]) < abs(b[m] - O[m]) for m in ms)
def word(a, b, ms=M):
    w, n, A, B = won(a, b, ms), len(ms), off(a, ms), off(b, ms); l = ms[-8:]
    return 'worth building' if w >= .7 * n and won(a, b, l) >= 5 and A < B else 'caution' if A <= .9 * B and w >= n / 2 else 'skip'
def line(t, a, b, ms=M): pr('  %-66s n %2d  won %2d  %.2f v %.2f  (%.1f%% smaller)  %s' % (t, len(ms), won(a, b, ms), off(a, ms), off(b, ms), 100 * (1 - off(a, ms) / off(b, ms)), word(a, b, ms) if len(ms) >= 12 else 'too few'))
MAIN = ours()

# forecasts without wind
def total(i, n, m): assert all(seen(i - j, m) for j in range(1, n + 1)); return sum(O[i - j] for j in range(1, n + 1))
def past_years(m, years, n=0): return st.mean(O[m - 12 * y] * (total(m, n, m) / total(m - 12 * y, n, m) if n else 1) for y in range(1, years + 1))
def ly(m): r = LY[m]; return float(r['hebei_mwh']) / float(r['hebei_yearago'])
def extra(m):
    n = m % 12
    if not n: return 1
    r = LY[m]; return total(m, n, m) / total(m - 12, n, m) / ((float(r['hebei_ytd']) - float(r['hebei_mwh'])) / (float(r['hebei_ytd_yearago']) - float(r['hebei_yearago'])))
def col(f): return {m: f(m) for m in M}
def fallback(f, x=True): return {m: O[m - 12] * ly(m) * (extra(m) if x else 1) if m in IN else f(m) for m in M}
CAP = {int(k): v for k, v in FC['group_wind_capacity_mw'].items()}; CD = {int(k): day(v) for k, v in FC['annual_report_dates'].items()}
def farm(m): y = max(a for a in CD if CD[a] <= cut[m]); return CAP[y] / CAP[y - 1]
R = {'same month last year': col(lambda m: O[m - 12])}
for n in (1, 3, 6, 12): R[f'last year x growth of {n}'] = col(lambda m: past_years(m, 1, n))
R['last year x printed farm growth'] = col(lambda m: O[m - 12] * farm(m))
R['2 years'] = col(lambda m: past_years(m, 2)); R['3 years'] = col(lambda m: past_years(m, 3))
R['2 years x growth of 3'] = col(lambda m: past_years(m, 2, 3)); R['3 years x growth of 3'] = col(lambda m: past_years(m, 3, 3)); R['2 years x growth of 12'] = col(lambda m: past_years(m, 2, 12))
for y in (2, 3): R[f'last month x usual season, {y} years'] = col(lambda m: O[m - 1] * st.mean(O[m - 12 * i] / O[m - 12 * i - 1] for i in range(1, y + 1)))
for n in (1, 3, 4, 6, 12): R[f'average of last {n}'] = col(lambda m: total(m, n, m) / n)
half = lambda a, b: {m: (a[m] + b[m]) / 2 for m in M}
R['half last year, half last month'] = half(R['same month last year'], R['average of last 1'])
R['half last year x growth of 12, half 2 years x growth of 12'] = half(R['last year x growth of 12'], R['2 years x growth of 12'])
R['half last year x growth of 3, half 2 years'] = half(R['last year x growth of 3'], R['2 years'])
R['Longyuan, else last year'] = fallback(lambda m: O[m - 12], False); R['Longyuan, else last year x growth of 12'] = fallback(lambda m: past_years(m, 1, 12), False)
R['Longyuan, else 2 years x growth of 12'] = fallback(lambda m: past_years(m, 2, 12), False)
TOP = 'Longyuan x extra growth, else 2 years x growth of 12'; R[TOP] = fallback(lambda m: past_years(m, 2, 12))
order = sorted(R, key=lambda n: off(R[n])); HARD = R[order[0]]

pr('\n2. FROZEN SCORE, own code'); pr('  rivals', len(R), '| hardest:', order[0]); line('all 35', MAIN, HARD); line('last 8', MAIN, HARD, M[-8:])
for y in (2024, 2025, 2026): line(str(y), MAIN, HARD, [m for m in M if m // 12 == y])
line('without quarter-end months', MAIN, HARD, [m for m in M if m % 3 != 2]); line('quarter-end months (by subtraction)', MAIN, HARD, [m for m in M if m % 3 == 2])
line('from November 2024 on', MAIN, HARD, [m for m in M if m >= num('2024-11')])
line('second grade, against no growth step', MAIN, ours(growth=0))
one = [(word(MAIN, HARD, [x for x in M if x != m]), 1 - off(MAIN, [x for x in M if x != m]) / off(HARD, [x for x in M if x != m])) for m in M]
pr('  each month removed:', {w: sum(a == w for a, _ in one) for w in {a for a, _ in one}}, '| our miss smaller by %.0f%% to %.0f%%' % (100 * min(b for _, b in one), 100 * max(b for _, b in one)))
two = [word(MAIN, HARD, [x for x in M if x not in c]) for c in itertools.combinations(M, 2)]; pr('  any two removed:', {w: two.count(w) for w in set(two)}, 'of', len(two))
pr('  wins that can flip before under half are won:', won(MAIN, HARD) - 18, '(18 of 35 is the least that is at least half)')

LIM = off(MAIN) / .9; pr('\n3. HARDER FORECASTS WITHOUT WIND (made after the score). Under %.2f our 10%% margin fails; under 18 won also fails' % LIM)
fails = lambda f: off(f) < LIM or won(MAIN, f) < 18
PLAIN = half(R[order[0]], R[order[1]]); pr('  the two hardest named:', order[0], '|', order[1]); line('PLAIN MIX: half of each', MAIN, PLAIN); line('  its last 8', MAIN, PLAIN, M[-8:])
for n in order[2:6]: line('half hardest, half ' + n, MAIN, half(HARD, R[n]))
for k in (3, 4, 5, 6, 8, 10, 25): line(f'average of the {k} hardest named', MAIN, {m: st.mean(R[n][m] for n in order[:k]) for m in M})
pairs = {(a, b): half(R[a], R[b]) for a, b in itertools.combinations(R, 2)}
pr('  all half-and-half pairs of the 25 named:', len(pairs), '| miss under the line', sum(off(f) < LIM for f in pairs.values()), '| under 18 won', sum(won(MAIN, f) < 18 for f in pairs.values()), '| either', sum(fails(f) for f in pairs.values()), '| best %.2f' % min(off(f) for f in pairs.values()))
for n in (y for y in sorted(pairs, key=lambda n: off(pairs[n])) if fails(pairs[y])): pr('     %.2f, won %d: %s + %s' % (off(pairs[n]), won(MAIN, pairs[n]), *n))
grid = {}
for y in (1, 2, 3):
    for n in (0, 1, 3, 4, 6, 12):
        try: f = col(lambda m: past_years(m, y, n))
        except AssertionError: continue
        t = f'{y} year(s)' + (f' x growth of {n}' if n else ''); grid[t] = f; grid['Longyuan, else ' + t] = fallback(lambda m: past_years(m, y, n), False); grid['Longyuan x extra growth, else ' + t] = fallback(lambda m: past_years(m, y, n))
pr('  joins: years 1 to 3, growth over 0, 1, 3, 4, 6, 12 months, alone or as the fallback to Longyuan:', len(grid), '| fail', sum(fails(f) for f in grid.values()))
for n in sorted(grid, key=lambda n: off(grid[n])): 
    if fails(grid[n]): line('   ' + n, MAIN, grid[n])
for w in (.3, .4, .6, .7): line(f'weight {w} hardest, {1 - w:.1f} average of 3 years', MAIN, {m: w * HARD[m] + (1 - w) * R["3 years"][m] for m in M})
pr('  No hindsight: before each month, average the k named rivals with the best record so far, counted from January 2024 only (so the first choices rest on very few months; January 2024 itself uses the three-year average)')
for k in (1, 2, 3, 4, 5):
    f = {}
    for m in M:
        past = [t for t in M if t < m and seen(t, m)]; f[m] = st.mean(R[n][m] for n in sorted(R, key=lambda n: off(R[n], past))[:k]) if past else R['3 years'][m]
    line(f'best {k} so far', MAIN, f)
g = {m: word(MAIN, PLAIN, [x for x in M if x != m]) for m in M}; pr('  plain mix, each month removed:', {w: list(g.values()).count(w) for w in set(g.values())}, '| caution without', [name(m) for m in M if g[m] == 'caution'])
random.seed(1); B = [random.choices(M, k=35) for _ in range(4000)]
for t, r in (('hardest named', HARD), ('plain mix', PLAIN)): pr('  months drawn again at random, share reaching caution or better, against the', t + ': %.0f%%' % (100 * st.mean(off(MAIN, b) <= .9 * off(r, b) and won(MAIN, r, b) >= 17.5 for b in B)), '| our miss smaller at all: %.0f%%' % (100 * st.mean(off(MAIN, b) < off(r, b) for b in B)))
line('information only: side version, two years as base, v plain mix', ours(years=2), PLAIN); line('information only: no growth step, v plain mix', ours(growth=0), PLAIN)
line('information only: half ours, half plain mix, v plain mix', half(MAIN, PLAIN), PLAIN)

pr('\n4. WAS THE WIND FILE IN PRINT? (date the server gives each monthly file, against the forecast date)')
LM = {}
for r in table(H / 'requests_log.csv'):
    k = re.search(r'flx\.(\d{4})(\d\d)\.grb$', r['url'])
    if k and r['last_modified']: LM[num(k[1] + '-' + k[2])] = dt.datetime.strptime(r['last_modified'][5:25], '%d %b %Y %H:%M:%S').date()
late = [m for m in M if LM[m] > cut[m]]; live = [m for m in M if m not in late]
pr('  file dated after the forecast date:', len(late), 'of 35:', name(late[0]), 'to', name(late[-1]), '| exceptions:', [name(m) for m in M if m > num('2025-12') and m in late]); pr('  dated by the forecast date:', [name(m) for m in live])
line('months whose file was there', MAIN, HARD, live); line('months whose file was not', MAIN, HARD, late); line('months whose file was there, v plain mix', MAIN, PLAIN, live)
gap = sorted((P[m] - dt.date(m // 12, m % 12 + 1, calendar.monthrange(m // 12, m % 12 + 1)[1])).days - 2 for m in M); pr('  lead in days, all months:', gap[0], 'to', gap[-1], 'middle', st.median(gap))

pr('\n5. OLD QUARTERS (April 2017 to 2019), exponent 1.5')
q = {num(p): float(r['mwh']) for p, r in raw.items() if r['kind'] == 'quarter' and p < '2020'}
for p, r in raw.items():
    if p < '2018': q[num(p) - 12] = float(r['mwh']) / (1 + float(r['yoy']) / 100)
w3 = lambda i: st.mean(W[i - j] for j in range(3)); T = [i for i in sorted(q) if i >= num('2017-06')]
F = {i: q[i - 12] * (w3(i) / w3(i - 12)) ** 1.5 * q[i - 3] / (q[i - 15] * (w3(i - 3) / w3(i - 15)) ** 1.5) for i in T}; a = lambda f: 100 * st.mean(abs(f[i] / q[i] - 1) for i in T)
pr('  quarters', len(T), '| ours %.2f, same quarter last year %.2f' % (a(F), a({i: q[i - 12] for i in T})), '| won', sum(abs(F[i] - q[i]) < abs(q[i - 12] - q[i]) for i in T))
open(H / 'out_review.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(OUT) + '\n')
