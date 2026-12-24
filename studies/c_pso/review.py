"""Independent rescoring of the Pakistan State Oil test. Written from frozen_choices.json and frozen_amendment.json, without importing or copying score.py.
Run from this folder: python -X utf8 review.py"""
import csv, datetime as dt, pathlib
H = pathlib.Path(__file__).resolve().parent
day = dt.date.fromisoformat
rd = lambda f: list(csv.DictReader(open(H / f, encoding='utf8')))
num = lambda x: float(x) if x not in ('', None) else None
QS = [f'{y}Q{q}' for y in range(2016, 2027) for q in range(1, 5)]
back = lambda q, n: QS[QS.index(q) - n]
mon = lambda q: [f'{q[:4]}-{m:02d}' for m in range(int(q[5]) * 3 - 2, int(q[5]) * 3 + 1)]
def days(q):
    a = dt.date(int(q[:4]), int(q[5]) * 3 - 2, 1)
    while f'{a.year}Q{(a.month + 2) // 3}' == q: yield a; a += dt.timedelta(1)

def steps(rows, col):
    """start date -> value; the last row of a day counts"""
    return sorted({day(r['date']): float(r[col]) for r in rows if r[col]}.items())
def at(s, d):
    v = None
    for a, x in s:
        if a > d: break
        v = x
    return v

def build(months=None, kt=(1.351, 1.190, 1.250), gst=True, gst_edit=None, fo_scale=1, jet_as_diesel=False, less=0.0, mix=None):
    """forecasts and rivals per quarter; returns list of dicts"""
    P, G, F = rd('prices.csv'), rd('gst.csv'), rd('fo_prices.csv')
    if gst_edit: G = [gst_edit(dict(r)) for r in G]
    p = {k: steps(P, k) for k in ('ms', 'hsd', 'sko')}; g = {k: steps(G, k) for k in ('ms', 'hsd', 'sko')}
    net = lambda k, d: (at(p[k], d) - less) / (1 + (at(g[k], d) / 100 if gst else 0))
    fo = [(day(r['date']), float(r['price'])) for r in F if r['date'] >= '2017']
    ratio = [(d, x / (net('hsd', d) * kt[1] * 1000)) for d, x in fo]
    def fo_price(d):
        past = [x for x in fo if x[0] <= d]
        if (d - past[-1][0]).days <= 60: return past[-1][1] * fo_scale
        return sum([x for a, x in ratio if a <= d][-8:]) / 8 * net('hsd', d) * kt[1] * 1000 * fo_scale
    M = {r['month']: r for r in rd('tonnes.csv')}
    for m, v in (months or {}).items(): M[m] = dict(M[m], pso=str(v))
    V = {}
    for q in QS[8:]:
        if not all(m in M for m in mon(q)): continue
        t = {c: sum(float(M[m][c]) for m in mon(q)) for c in ('pso', 'ind', 'ind_ms', 'ind_hsd', 'ind_fo')}
        D = list(days(q)); avg = lambda f: sum(map(f, D)) / len(D)
        a = dict(ms=avg(lambda d: net('ms', d)) * kt[0] * 1000, hsd=avg(lambda d: net('hsd', d)) * kt[1] * 1000, fo=avg(fo_price),
                 sko=avg(lambda d: net('hsd' if jet_as_diesel else 'sko', d)) * (kt[1] if jet_as_diesel else kt[2]) * 1000)
        w = t['ind_ms'] * a['ms'] + t['ind_hsd'] * a['hsd'] + t['ind_fo'] * a['fo'] + (t['ind'] - t['ind_ms'] - t['ind_hsd'] - t['ind_fo']) * a['sko']
        V[q] = dict(t, A=w / t['ind'], p_ms=a['ms'], p_hsd=a['hsd'], news=day(M[mon(q)[2]]['news_date']))
    R = {r['quarter']: (float(r['petroleum']), day(r['results_date']), day(r['public_date'])) for r in rd('revenue.csv')}
    out = []
    for q in QS[10:]:
        if '2020' <= q[:4] <= '2023' or q not in R: continue
        l = back(q, 1)
        if q not in V or l not in V or l not in R: continue
        f = max(V[q]['news'], R[l][2]); v = lambda x: R[x][0] if x in R and R[x][2] <= f else None
        r, y, z, y2 = v(l), v(back(q, 4)), v(back(q, 5)), v(back(q, 8)); g_ = lambda k: V[q][k] / V[l][k]
        out.append(dict(q=q, f=f, res=R[q][1], act=R[q][0], form=r * g_('pso') * g_('A'), tonnes=r * g_('pso'), market=r * g_('ind') * g_('A'),
                        S_last=r, S_yearago=y, S_growth=y * r / z, S_avg2y=(y + y2) / 2, S_price=r * (g_('p_ms') + g_('p_hsd')) / 2))
    return out
RIV = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_price']
miss = lambda r, c: abs(r[c] / r['act'] - 1) * 100
mean = lambda x: sum(x) / len(x) if x else float('nan')
def score(T, c='form', show=True, name='', drop=()):
    T = [r for r in T if r['q'] not in drop]
    hm = {s: mean([miss(r, s) for r in T]) for s in RIV}; h = min(hm, key=hm.get)
    w = [miss(r, c) < miss(r, h) and r['res'] > r['f'] for r in T]; e = T[-8:]
    s = f"{name:58}{sum(w):>3} of {len(T):<3} {mean([miss(r, c) for r in T]):5.2f} v {hm[h]:5.2f} ({h}); last 8 {sum(w[-8:])}, {mean([miss(r, c) for r in e]):.2f} v {mean([miss(r, h) for r in e]):.2f}"
    if show: print(s)
    return hm, h, w

if __name__ == '__main__':
    T = build(); O = {r['quarter']: r for r in rd('periods_first.csv')}
    print('1. Against the study\'s output (largest relative difference per column)')
    for a, b in (('act', 'actual'), ('form', 'form'), ('tonnes', 'F_tonnes'), ('market', 'X_industry'), *((s, s) for s in RIV)):
        print(f"   {a:10}", f"{max(abs(r[a] / float(O[r['q']][b]) - 1) for r in T):.1e}")
    print('   same quarters:', [r['q'] for r in T] == list(O), '; same dates:', all(str(r['f']) == O[r['q']]['forecast_date'] and str(r['res']) == O[r['q']]['results_date'] for r in T))
    hm, h, w = score(T, name='as frozen'); print('   simple forecasts:', {k: round(v, 2) for k, v in hm.items()})
    for r, x in zip(T, w): print('  ', r['q'], r['f'], r['res'], (r['res'] - r['f']).days, f"{(r['form'] / r['act'] - 1) * 100:+.1f} v {(r[h] / r['act'] - 1) * 100:+.1f}", 'won' if x else 'LOST')
    score(T, 'market', name="whole market's tonnes x price"); score(T, 'tonnes', name='PSO tonnes only')
    b = sum(miss(r, 'form') < miss(r, 'market') for r in T); print('   PSO tonnes x price beats whole market x price in', b, 'of', len(T))

    print('\n2. Quarters whose typed tonnes were first printed AFTER the forecast date')
    late = {'2019Q1': 'Oct to Dec 2018 from news of Nov 2019 to Jan 2021; Mar 2019 from Apr 2020', '2019Q4': 'Dec 2019 from Jan 2021', '2024Q2': 'Jun 2024 from Jul 2025', '2024Q3': 'base quarter holds Jun 2024, from Jul 2025'}
    for k, v in late.items(): print('  ', k, v)
    score(T, name='without 2019Q1', drop=['2019Q1']); score(T, name='without 2019Q4', drop=['2019Q4']); score(T, name='without both 2019 quarters', drop=['2019Q1', '2019Q4'])
    score(T, name='without the two quarters that use June 2024', drop=['2024Q2', '2024Q3']); score(T, name='only quarters whose tonnes were all in print', drop=list(late))
    score(T, name='also without October 2024 (in print in time, rebuilt)', drop=list(late) + ['2024Q4', '2025Q1'])

    print('\n3. June 2024 from what was in print on 2 July 2024 ("flat in June", "down 9% for the year")')
    fy23 = .504 * 16610; known = .508 * 3770 + sum(float(r['pso']) for r in rd('tonnes.csv') if '2023-10' <= r['month'] <= '2024-05'); yr = .91 * fy23 - known
    for n, v in (('flat on May 2024: 665', 665), (f'year total down 9%, less the other months: {yr:.0f}', yr), ('low: 600', 600), ('high: 700', 700)):
        X = {r['q']: r for r in build(months={'2024-06': v})}; r = X['2024Q2']; s = X['2024Q3']
        print(f"   {n:52} 2024Q2 {(r['form'] / r['act'] - 1) * 100:+.1f} v {(r['S_price'] / r['act'] - 1) * 100:+.1f}   2024Q3 {(s['form'] / s['act'] - 1) * 100:+.1f} v {(s['S_price'] / s['act'] - 1) * 100:+.1f}")

    print("\n4. 2018-2019 tonnes checked against PSO's own reports")
    h19, q19 = .409 * 9220, .402 * 4700; q4 = h19 - q19; tn = {r['month']: float(r['pso']) for r in rd('tonnes.csv')}
    s = lambda a, b: sum(v for k, v in tn.items() if a <= k <= b)
    print(f"   Oct-Dec 2018: typed {s('2018-10', '2018-12'):.0f}; from the half-year report (40.9% of 9.22m less 40.2% of 4.70m) {q4:.0f}")
    q4b = h19 * 1.044 - s('2019-07', '2019-09'); print(f"   Oct-Dec 2019: typed {s('2019-10', '2019-12'):.0f}; from the half-year report (+4.4% on the year), printed only with the results, {q4b:.0f}")
    dec18 = q4 - 732 / 1.02 - 665 / 1.21; dec19 = dec18 * 1.06; print(f"   December 2019 from what was public on 7 Jan 2020 (+6% on December 2018 taken from the half-year report): {dec19:.0f}; typed {tn['2019-12']:.0f}")
    k = q4 / s('2018-10', '2018-12'); A = {m: tn[m] * k for m in ('2018-10', '2018-11', '2018-12')}
    for n, m in (('Oct-Dec 2018 from the half-year report', A), ('December 2019 from what was public then', {'2019-12': dec19}), ('Oct-Dec 2019 from the later half-year report', {'2019-12': q4b - 732 - 665}), ('both 2019 bases from what was public', {**A, '2019-12': dec19})):
        X = build(months=m); score(X, name=n); print('      ', *(f"{r['q']} {(r['form'] / r['act'] - 1) * 100:+.1f} v {(r['S_price'] / r['act'] - 1) * 100:+.1f};" for r in X[:2]))
    score(build(months={'2019-12': dec19}), name='the same, without 2019Q1 (needs March 2019, not in print)', drop=['2019Q1'])

    print('\n5. One input changed at a time')
    def dec(ms, hsd):
        def e(r):
            if r['date'] == '2018-12-01': r.update(ms=str(ms), hsd=str(hsd), sko=str(hsd))
            return r
        return e
    score(build(gst_edit=dec(4.5, 12)), name='December 2018 sales tax as in November (4.5, 12)'); score(build(gst_edit=dec(17, 17)), name='December 2018 sales tax 17')
    score(build(gst=False), name='no sales tax taken out'); score(build(fo_scale=.7), name='furnace oil 30% cheaper'); score(build(jet_as_diesel=True), name='jet and others priced as diesel')
    score(build(less=15), name='Rs 15 a litre of margins taken off every price'); score(build(kt=(1.33, 1.21, 1.25)), name='other litres per tonne')
    n, W = len(w), sum(w)
    print('\n6. Flips:', '; '.join(f'{k} fewer: {W - k} of {n} = {(W - k) / n:.0%}' for k in (1, 2, 3)), '| 2024 on, one fewer: 10 of 11')
