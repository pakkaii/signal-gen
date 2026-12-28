"""Independent review of the Largo test, written from frozen_choices.json. Reads data/ (kept local); prints scores and shares only.
data/review_prices.csv and data/review_averages.csv: European prices read by the reviewer in Largo's saved papers, with the day each was printed."""
import csv, json, io, zipfile, itertools, datetime as dt
from statistics import mean, median
R = lambda f: list(csv.DictReader(open('data/' + f, encoding='utf8')))
D = dt.date.fromisoformat
QS = [f'{y}Q{i}' for y in range(2015, 2027) for i in (1, 2, 3, 4)]
ago = lambda q, k: QS[QS.index(q) - k]
def span(q):
    y, m = int(q[:4]), 3 * int(q[5]) - 2; a = dt.date(y, m, 1); b = dt.date(y + (m == 10), (m + 3 - 1) % 12 + 1, 1); return a, b
qof = lambda y, m: f'{y}Q{(int(m) + 2) // 3}'
# --- inputs, customs and exchange rate worked out again from the raw files
usd, kg, months = {}, {}, {}
for r in json.load(open('data/customs_2825.json', encoding='utf8'))['data']['list']:
    if 'Marac' in r['noMunMinsgUf']:
        q = qof(r['year'], r['monthNumber']); usd[q] = usd.get(q, 0) + float(r['metricFOB']); kg[q] = kg.get(q, 0) + float(r['metricKG']); months.setdefault(q, []).append(int(r['monthNumber']))
z = zipfile.ZipFile('data/eurofxref-hist-2026-12-23.zip'); rates = {}
for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())):
    if r['USD'][:1].isdigit() and r['CAD'][:1].isdigit(): rates.setdefault(qof(r['Date'][:4], r['Date'][5:7]), []).append(float(r['CAD']) / float(r['USD']))
fx = {q: mean(v) for q, v in rates.items()}; px = {q: usd[q] / kg[q] for q in usd}
FI = {r['q']: r for r in R('figures.csv')}; SI = {r['q']: r for r in R('signals.csv')}; GU = {r['q']: r for r in R('guide.csv')}
BE = {r['q']: float(r['usd_lb']) for r in R('benchmark.csv')}
SPOT = [(D(r['seen_on']), D(r['printed']), float(r['usd_lb'])) for r in R('review_prices.csv')]; EARLY = {r['q']: (D(r['printed']), float(r['usd_lb'])) for r in R('review_averages.csv')}
f_ = lambda s: float(s) if s else None
rel = {q: D(r['release']) for q, r in FI.items()}
C = [q for q in QS if '2018Q1' <= q <= '2026Q3' and not '2020' <= q[:4] <= '2023']
NEW = ''   # '' first prints; 'figure' newest implied by later totals; 'both' also corrected tonnes
def own(q): s = SI[q]; return bool(s['sold']) and (rel[q] - D(s['notice'])).days >= 5
def day(q):
    ten = span(q)[1].replace(day=10); return max(ten, D(SI[q]['notice'])) if own(q) else ten
def value(q, i):
    """past quarter i as in print when q is forecast"""
    t = day(q)
    if i not in FI or rel[i] > t: return None
    n = QS[QS.index(i) + 4] if QS.index(i) + 4 < len(QS) else None; r = FI[i]; v = f_(r['sales'])
    if v is None and n in FI and rel[n] <= t: v = f_(FI[n]['sales_ya'])
    if NEW and i == '2018Q1' and rel['2018Q2'] <= t < rel['2019Q1']: v = CUM['2018H1'] - f_(FI['2018Q2']['sales'])
    if NEW and i == '2017Q1' and t >= rel['2018Q2']: v = CUM['2017H1'] - f_(FI['2018Q2']['sales_ya'])
    if v is None: v = f_(r['revenue'])
    if r['cur'] != FI[q]['cur']: v = v / fx[i] if r['cur'] == 'CAD' else v * fx[i]
    return v
def tons(q, i):
    s = SI[i]
    if NEW == 'both' and i != q and s['sold_later'] and rel[i] <= day(q): return f_(s['sold_later'])
    return f_(s['sold']) or f_(s['sold_later'])
cad = lambda q: FI[q]['cur'] == 'CAD'
def ours(q, qty=True, back=4, exports_only=False):
    W = [ago(q, k) for k in range(1, back + 1)]; mine = own(q) and not exports_only and sum(1 for i in [ago(q, k) for k in (1, 2, 3, 4)] if tons(q, i)) >= 2
    t = (lambda i: tons(q, i)) if mine else (lambda i: kg[i] / 1000)
    w = lambda i: px[i] * (fx[i] if cad(q) else 1)
    use = [i for i in W if value(q, i) is not None and t(i)]
    return t(q) * w(q) * sum(value(q, i) for i in use) / sum(t(i) * w(i) for i in use)
# --- the European price as an outsider had it on the forecast date
def trail(q, last=False):
    t = day(q); p = sorted((a, v) for a, b, v in SPOT if b <= t); a, b = span(q)
    if last: return p[-1][1]
    x = []
    for n in range((b - a).days):
        d = a + dt.timedelta(n); lo = [k for k in p if k[0] <= d]; hi = [k for k in p if k[0] > d]
        if lo and hi: x.append(lo[-1][1] + (hi[0][1] - lo[-1][1]) * (d - lo[-1][0]).days / (hi[0][0] - lo[-1][0]).days)
        else: x.append((lo[-1] if lo else hi[0])[1])
    return mean(x)
def bench(mode, q, i):
    if mode == 'exact': return BE[i]
    t = day(q)
    if i == q:
        if i in EARLY and EARLY[i][0] <= t: return EARLY[i][1]
        if mode == 'last average': return bench(mode, q, ago(q, 1))
        return trail(q, mode == 'last spot')
    if i in EARLY and i < '2018' and t < rel[QS[QS.index(i) + 4]]: return EARLY[i][1]
    return BE[i]
def rivals(q, mode='exact', guide=True):
    o = {}
    for e in (0, .5, 1):
        v = {}
        for k in range(1, 9):
            i = ago(q, k); x = value(q, i)
            if x is not None and e: x *= (bench(mode, q, q) / bench(mode, q, i)) ** e * (fx[q] / fx[i] if cad(q) else 1)
            v[k] = x
        A = lambda n: mean(v[k] for k in range(1, n + 1) if v[k] is not None)
        b = {'L1': v[1], 'YA': v[4], 'M3': A(3), 'M4': A(4), 'M6': A(6), 'M8': A(8), 'YAG': v[4] * v[1] / v[5]}
        g = GU[q]; w = (lambda i: tons(q, i)) if g['kind'] == 'sold' else (lambda i: f_(SI[i]['made'])); W = [k for k in (1, 2, 3, 4) if v[k] is not None and w(ago(q, k))]
        b['GD'] = float(g['tonnes']) * sum(v[k] for k in W) / sum(w(ago(q, k)) for k in W)
        for k in b: o[f'{k}|p{e}'] = b[k]
        for x, y in itertools.combinations(b, 2): o[f'half {x} half {y}|p{e}'] = (b[x] + b[y]) / 2
    if guide:
        G = {r['q']: float(r['value']) for r in R('revguide.csv')}; o.update({k + '|guide': G.get(q, v) for k, v in list(o.items())})
    return o
truth = {q: float(FI[q]['sales']) for q in FI if FI[q]['sales']}
def miss(fc, Q, m):
    c = {q: fx[q] if cad(q) else 1 for q in Q}; av = mean(truth[q] / c[q] for q in Q)
    return [abs(fc[q] - truth[q]) / c[q] / (av if m == 1 else truth[q] / c[q]) for q in Q]
def judge(fc, RV, Q, t, fixed=None, show=True):
    out = []
    for m in (1, 2):
        a = miss(fc, Q, m); T = sorted((mean(miss({q: RV[q][k] for q in Q}, Q, m)), k) for k in RV[Q[0]]); h = fixed or T[0][1]; b = miss({q: RV[q][h] for q in Q}, Q, m)
        w = [x < y - 1e-12 for x, y in zip(a, b)]; n = len(Q); l8 = sum(w[-8:])
        v = 'too few' if n < 12 else 'worth building' if sum(w) / n >= .7 and l8 >= 5 and mean(a) < mean(b) else 'caution' if mean(a) <= .9 * mean(b) and sum(w) / n >= .5 else 'skip'
        if show: print(f'{t:52s} m{m} {v:14s} won {sum(w):2d}/{n} last8 {l8} miss {mean(a):6.1%} vs {mean(b):6.1%} [{h}]')
        out.append((v, h, T))
    return out
if __name__ == '__main__':
    import score as sc
    print('customs quarters with months other than the right three:', [q for q in C + [ago('2018Q1', k) for k in (1, 2, 3, 4)] if sorted(months[q]) != [3 * int(q[5]) - 2 + j for j in range(3)]])
    fc = {q: ours(q) for q in C}; RV = {q: rivals(q) for q in C}
    print('1. REBUILT. largest relative difference to score.py: main', f"{max(abs(fc[q] / sc.model(q, sc.P) - 1) for q in C):.1e}", ' all rivals', f"{max(abs(RV[q][k] / v - 1) for q in C for k, v in sc.rivals(q).items() if v):.1e}", ' names', len(RV[C[0]]))
    judge(fc, RV, C, 'as scored')
    print('\n2. WHEN THE PRICE WAS PRINTED: quarters whose own average stood in a Largo paper on the forecast date:', [q for q in C if q in EARLY and EARLY[q][0] <= day(q)])
    print('   the revenue guide for 2018Q2 was printed 2018-07-17; the forecast date is', day('2018Q2'))
    print('   newest dated price used, days before the forecast date:', {q: (day(q) - max(b for a, b, v in SPOT if b <= day(q))).days for q in C if not (q in EARLY and EARLY[q][0] <= day(q))})
    for t in ('trail', 'last spot', 'last average'):
        x = {q: bench(t, q, q) / BE[q] - 1 for q in C}; print(f'   {t}: distance from the true average, middle {median(map(abs, x.values())):.1%}, largest', *(f'{q} {x[q]:+.0%}' for q in sorted(x, key=lambda q: -abs(x[q]))[:4]))
    print('\n3. RIVALS WITH ONLY WHAT WAS FREE AND PRINTED ON THE FORECAST DATE (no revenue guide)')
    judge(fc, {q: rivals(q, guide=False) for q in C}, C, 'exact average, late revenue guide out')
    ALL = {q: {} for q in C}
    for t in ('trail', 'last spot', 'last average'):
        V = {q: rivals(q, t, False) for q in C}; r = judge(fc, V, C, t); print('      next:', '; '.join(f'{k} {v:.1%}' for v, k in r[0][2][1:4]))
        for q in C: ALL[q].update({f'{k} {t}': v for k, v in V[q].items()})
        if t == 'trail': TR = V; best = r[0][1]
    judge(fc, ALL, C, 'hardest of all three')
    judge(fc, {q: {k: v for k, v in TR[q].items() if k.endswith('p0')} for q in C}, C, 'no price step at all')
    for t, Q in (('2018 to 2019', C[:8]), ('2024 to 2026', C[8:])): judge(fc, TR, Q, f'trail, {t}'); judge(fc, TR, Q, f'trail, {t}, same judge', best)
    lo = {}
    for q in C:
        Z = [x for x in C if x != q]; vs = [v[0] for v in judge(fc, TR, Z, '', show=False)]; lo.setdefault(min(vs, key=['skip', 'caution', 'worth building'].index), []).append(q)
    print('   leave one out, trail:', {k: len(v) for k, v in lo.items()})
    for m in (0, 1):
        c = {}
        for k in TR[C[0]]: v = judge(fc, TR, C, '', k, False)[m][0]; c[v] = c.get(v, 0) + 1
        print(f'   verdict if each of the 108 were the judge, m{m + 1}:', c)
    print('\n4. NEWEST VALUE IN PRINT')
    FT = open('data/review_totals.csv', encoding='utf8'); CUM = {r['k']: float(r['v']) for r in csv.DictReader(FT)}
    print('   quarters whose first print differs from the later year-ago column (same currency):', [q for q in FI if QS.index(q) + 4 < len(QS) and QS[QS.index(q) + 4] in FI and FI[q]['sales'] and FI[QS[QS.index(q) + 4]]['cur'] == FI[q]['cur'] and FI[QS[QS.index(q) + 4]]['sales_ya'] != FI[q]['sales']])
    for NEW in ('figure', 'both'):
        f2 = {q: ours(q) for q in C}; print('  ', NEW, '- forecasts that move:', *(f'{q} {f2[q] / fc[q] - 1:+.1%}' for q in C if abs(f2[q] / fc[q] - 1) > 1e-9))
        judge(f2, {q: rivals(q) for q in C}, C, f'{NEW}, rivals as scored'); judge(f2, {q: rivals(q, 'trail', False) for q in C}, C, f'{NEW}, rivals on printed prices')
    NEW = ''
    print('\n5. Tonnes under the supply agreement (counted in the notice, not booked as sales) taken out of forecast and later ratios')
    for q, r in {r['q']: r for r in R('review_supply.csv')}.items():
        for k in ('sold', 'sold_later'): SI[q][k] = r['tonnes']
    f3 = {q: ours(q) for q in C}; judge(f3, RV, C, 'as scored rivals'); judge(f3, {q: rivals(q, 'trail', False) for q in C}, C, 'rivals on printed prices')
