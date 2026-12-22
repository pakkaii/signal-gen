"""Independent rebuild of the Embraer business-jet test, from the extraction CSVs only (no import of the test's code)."""
import csv, datetime as dt, pathlib, itertools, statistics as st
H = pathlib.Path(__file__).resolve().parent; X = H / 'extraction'
d = dt.date.fromisoformat
def rd(p): return list(csv.DictReader(open(p, encoding='utf-8')))
def key(s): return int(s[:4]) * 4 + int(s[5]) - 1
def lab(k): return f'{k // 4}Q{k % 4 + 1}'
def qend(k):
    y, q = divmod(k, 4); return (dt.date(y + (q == 3), (q * 3 + 3) % 12 + 1, 1) - dt.timedelta(1))
BASE = {key(r['quarter']): dict(rev=float(r['exec_revenue_usd_m']), L=int(r['light_jets']), M=int(r['larger_jets']), res=d(r['results_date'])) for r in rd(X / 'exec_reported.csv')}
BASE[key('2022Q2')]['res'] = d('2022-08-04')                     # amendment, change 2
DEL = {key(r['quarter']): d(r['delivery_release_date']) for r in rd(X / 'delivery_dates.csv')}
G = [(d(r['given_on']), int(r['year']), float(r['midpoint_usd_m'])) for r in rd(X / 'exec_guidance.csv') if r['midpoint_usd_m']]
RV = X / 'delivery_dates_review.csv'
NEW = {key(r['quarter']): d(r['delivery_release_date']) for r in rd(RV) if r['delivery_release_date']} if RV.exists() else {}
FIRST, LAST = key('2012Q1'), key('2026Q3')
OUT = lambda k: not 2020 <= k // 4 <= 2023
w = lambda k: 4.0 if k // 4 <= 2014 else 2.5


def build(B=BASE, dates=DEL, day=22, guid=G, wt=w, bases=None, fixed=None, guidbar=None, latest=None):
    """bases: {quarter: revenue} used as an INPUT in place of the first-printed figure (the actual stays first-printed).
    latest: {quarter: (date, revenue)} a later-printed figure, used as an input once public on the forecast date."""
    bases = bases or {}; latest = latest or {}; T = {}
    for k in range(FIRST, LAST + 1):
        fd = dates.get(k, qend(k) + dt.timedelta(day))
        def r(j):
            if j in latest and latest[j][0] <= fd: return latest[j][1]
            return bases.get(j, B[j]['rev']) if j in B and B[j]['res'] <= fd else None
        W = lambda j: B[j]['L'] + wt(k if j == k else j) * B[j]['M']
        t = dict(actual=B[k]['rev'], lead=(B[k]['res'] - fd).days, form=r(k - 4) * W(k) / W(k - 4), last=r(k - 1), ya=r(k - 4), avg2=(r(k - 4) + r(k - 8)) / 2)
        t['growth'] = r(k - 4) * r(k - 1) / r(k - 5) if r(k - 5) else None
        g = sorted(x for x in guid if x[1] == k // 4 and x[0] <= fd)
        t['guid'] = g[-1][2] - r(k - 1) - r(k - 2) - r(k - 3) if k % 4 == 3 and g else None
        T[k] = t
    m = lambda k, c: abs(T[k][c] / T[k]['actual'] - 1) * 100
    pre = [k for k in T if OUT(k) and k <= LAST - 8 and T[k]['growth'] is not None]
    hm = {c: st.mean(m(k, c) for k in pre) for c in ('last', 'ya', 'growth', 'avg2')}
    hard = fixed or min(hm, key=hm.get)
    gq = [k for k in T if OUT(k) and T[k]['guid'] is not None]
    gm = (st.mean(m(k, 'guid') for k in gq), st.mean(m(k, hard) for k in gq)) if gq else (9e9, 0)
    useg = gm[0] < gm[1] if guidbar is None else guidbar
    for k in T:
        t = T[k]; t['is'] = 'guid' if t['guid'] is not None and useg else hard; t['bar'] = t[t['is']]
        t['fm'], t['bm'] = m(k, 'form'), m(k, 'bar'); t['gap'] = t['bm'] - t['fm']; t['win'] = t['gap'] > 0 and t['lead'] > 0
        t['m'] = {c: m(k, c) for c in ('last', 'ya', 'growth', 'avg2', 'guid') if t[c] is not None}
    return T, hard, hm, gm


def head(T, f=OUT):
    s = [k for k in T if f(k)]; return f"{sum(T[k]['win'] for k in s)}/{len(s)} {st.mean(T[k]['fm'] for k in s):.2f} v {st.mean(T[k]['bm'] for k in s):.2f}"
L8 = lambda k: k > LAST - 8
def line(n, T): print(f"{n:62} outside {head(T):24} last8 {head(T, L8):22} before last 8 {head(T, lambda k: OUT(k) and not L8(k))}")


if __name__ == '__main__':
    T, hard, hm, gm = build()
    print('hardest', hard, {a: round(b, 2) for a, b in hm.items()}, 'guided', [round(x, 2) for x in gm]); line('frozen form', T)
    old = {key(r['quarter']): r for r in rd(H / 'periods.csv')}; bad = 0
    for k in T:
        o = old[k]
        for a, b in (('form', 'form'), ('bar', 'bar'), ('actual', 'actual'), ('lead', 'lead')):
            if abs(float(o[b]) - T[k][a]) > 1e-3 * max(1, abs(T[k][a])): bad += 1; print('MISMATCH', lab(k), a, T[k][a], o[b])
    print('quarters compared', len(T), 'mismatches', bad)
    print('\nclose calls outside 2020-23 (gap under 8 points):')
    for k in sorted((k for k in T if OUT(k) and abs(T[k]['gap']) < 8), key=lambda k: abs(T[k]['gap'])):
        t = T[k]; print(f"  {lab(k)} {'won ' if t['win'] else 'lost'} gap {t['gap']:+6.2f} form {t['fm']:5.2f} bar {t['bm']:5.2f} ({t['is']}) lead {t['lead']} jets {BASE[k]['L']}+{BASE[k]['M']}, year ago {BASE[k-4]['L']}+{BASE[k-4]['M']}")
    print('\nagainst each rival alone, outside 2020-23 / before last 8 / last 8')
    for c in ('last', 'ya', 'growth', 'avg2', 'guid'):
        o = []
        for f in (OUT, lambda k: OUT(k) and not L8(k), L8):
            s = [k for k in T if f(k) and c in T[k]['m']]
            o.append(f"{sum(T[k]['fm'] < T[k]['m'][c] and T[k]['lead'] > 0 for k in s)}/{len(s)} {st.mean(T[k]['fm'] for k in s):.1f} v {st.mean(T[k]['m'][c] for k in s):.1f}" if s else '-')
        print(f'  {c:7}', ' | '.join(o))
    for n, g in (('Q4', lambda k: k % 4 == 3), ('Q1-Q3', lambda k: k % 4 != 3), ('Q1', lambda k: k % 4 == 0), ('Q2', lambda k: k % 4 == 1), ('Q3', lambda k: k % 4 == 2), ('guided', lambda k: T[k]['guid'] is not None),
                 ('2012-14', lambda k: k // 4 < 2015), ('2015-19', lambda k: 2015 <= k // 4 < 2020), ('2024-26', lambda k: k // 4 > 2023)):
        s = [k for k in T if OUT(k) and g(k)]; f = st.mean(T[k]['fm'] for k in s)
        o = {c: (sum(T[k]['fm'] < T[k]['m'][c] for k in s), round(st.mean(T[k]['m'][c] for k in s), 1)) for c in ('ya', 'avg2')}
        h = min(o, key=lambda c: o[c][1]); print(f"  {n:8} of {len(s):2} form miss {f:5.1f}; year ago {o['ya']}, two-year {o['avg2']}; harder here: {h}; official bar wins {sum(T[k]['win'] for k in s)}")
    s = [k for k in T if OUT(k)]; print('  beats BOTH year-ago and two-year (and guidance where any):', sum(all(T[k]['fm'] < T[k]['m'][c] for c in ('ya', 'avg2') ) and (T[k]['guid'] is None or T[k]['fm'] < T[k]['m']['guid']) for k in s), 'of', len(s))
    print('\nVARIANTS')
    noj = [g for g in G if g[0] != d('2019-01-16')]
    line('2018Q4: last ordinary range (1,425)', build(guid=noj)[0]); t = build(guid=noj)[0][key('2018Q4')]; print('   2018Q4 bar', t['is'], round(t['bar'], 1), round(t['bm'], 2), 'form', round(t['fm'], 2), 'guided misses', [round(x, 2) for x in build(guid=noj)[3]])
    line('two-year average as bar everywhere, no guidance', build(guidbar=False)[0])
    r10 = {key('2010Q1'): 131.0, key('2010Q2'): 212.3, key('2010Q3'): 217.2, key('2010Q4'): 648.9}
    r17 = {key('2017Q1'): 175.4, key('2017Q2'): 280.6, key('2017Q3'): 217.6, key('2017Q4'): 606.7}
    for n, b in (('2010 inputs like for like (restated 2011)', r10), ('2017 inputs like for like (restated 2018)', r17), ('both', {**r10, **r17})):
        for g, gl in (('', G), (', ordinary 2018 range', noj)):
            Y = build(bases=b, guid=gl)[0]; line(n + g, Y); print('   changed:', [(lab(k), T[k]['win'], '->', Y[k]['win'], round(Y[k]['fm'], 2), round(Y[k]['bm'], 2)) for k in T if Y[k]['win'] != T[k]['win']])
    LP = {'2010Q1': ('2011-05-02', 131.0), '2010Q2': ('2011-07-28', 212.3), '2010Q3': ('2011-11-02', 217.2), '2010Q4': ('2012-03-20', 648.9), '2011Q2': ('2012-07-30', 247.4), '2011Q3': ('2012-10-23', 150.2), '2011Q4': ('2013-03-12', 604.1),
          '2017Q1': ('2018-04-27', 175.4), '2017Q2': ('2018-07-31', 280.6), '2017Q3': ('2018-10-30', 217.6), '2017Q4': ('2019-03-14', 606.7)}
    LP = {key(a): (d(b), c) for a, (b, c) in LP.items()}; Y = build(latest=LP)[0]; line('inputs: latest figure public on the day', Y); print('   changed:', [(lab(k), T[k]['win'], '->', Y[k]['win'], round(Y[k]['fm'], 2), round(Y[k]['bm'], 2)) for k in T if Y[k]['win'] != T[k]['win']])
    Y = build(latest=LP, guid=noj)[0]; line('   same, last ordinary 2018 range', Y); print('   changed:', [(lab(k), T[k]['win'], '->', Y[k]['win'], round(Y[k]['fm'], 2), round(Y[k]['bm'], 2)) for k in T if Y[k]['win'] != T[k]['win']])
    line('ordinary 2018 range, guidance kept as bar', build(guid=noj, guidbar=True)[0]); Y = build(guid=noj)[0]
    print('   ordinary 2018 range, script picks bar; changed:', [(lab(k), T[k]['win'], '->', Y[k]['win'], round(Y[k]['fm'], 2), round(Y[k]['bm'], 2)) for k in T if Y[k]['win'] != T[k]['win']])
    print('   2018Q4 counted as no lead because of the 16 Jan 2019 notice:', sum(T[k]['win'] for k in T if OUT(k)) - 1, 'of 43;  that notice alone missed by', round(T[key('2018Q4')]['m']['guid'], 2), '%')
    for n, f in (('without 2018', lambda k: OUT(k) and k // 4 != 2018), ('without 2012 (2010 base is another accounting basis)', lambda k: OUT(k) and k // 4 != 2012), ('2013 on, without 2018', lambda k: OUT(k) and k // 4 not in (2012, 2018))): print(f'{n:62}', head(T, f))
    for x in (1.0, 2.0, 2.5, 3.0, 4.0, 5.0): line(f'one weight throughout {x}', build(wt=lambda k: x)[0])
    for day in (20, 22, 23, 24, 25, 26, 28, 30, 35): line(f'unknown dates at day {day}', build(day=day)[0])
    if NEW:
        A = {**DEL, **NEW}; Y = build(dates=A)[0]; line('with the dates found in this review', Y)
        print('   ', {lab(k): Y[k]['lead'] for k in sorted(NEW)}, 'no lead:', [lab(k) for k in Y if Y[k]['lead'] <= 0], 'still assumed outside 2020-23:', [lab(k) for k in Y if OUT(k) and k not in A])
        for day in (25, 28, 30): line(f'    and the rest at day {day}', build(dates=A, day=day)[0])
    print('\nONE LARGER JET MORE OR FEWER (in the quarter, or in its year-ago quarter), outside 2020-23, gap under 8')
    for k in sorted((k for k in T if OUT(k) and abs(T[k]['gap']) < 8), key=lambda k: abs(T[k]['gap'])):
        o = []
        for j, s_ in itertools.product((k, k - 4), (1, -1)):
            B = {a: dict(b) for a, b in BASE.items()}; B[j]['M'] += s_
            if B[j]['M'] < 0: continue
            y = build(B)[0]; o.append(f"{lab(j)}{s_:+d}: {'win ' if y[k]['win'] else 'loss'} {y[k]['fm']:.1f}, total {sum(y[a]['win'] for a in y if OUT(a))}")
        print(f"  {lab(k)} now {'win ' if T[k]['win'] else 'loss'} | " + ' | '.join(o))
    import random
    rng = random.Random(1); ok = ok5 = 0; N = 1000; c = []
    for _ in range(N):
        B = {a: dict(b) for a, b in BASE.items()}
        for a in B:
            if rng.random() < .5: B[a]['M'] = max(0, B[a]['M'] + rng.choice((1, -1)))
        y = build(B)[0]; c.append(sum(y[a]['win'] for a in y if OUT(a))); ok += c[-1] >= 31
    print(f'  one jet added or removed in half the quarters, {N} trials: 31+ wins in {ok / N:.0%}; median {st.median(c)}, 5th to 95th {sorted(c)[50]}-{sorted(c)[950]}')
    print('\nSIGNED MISSES last 11:', [(lab(k), round((T[k]['form'] / T[k]['actual'] - 1) * 100, 1)) for k in range(LAST - 10, LAST + 1)], 'mean last 8', round(st.mean((T[k]['form'] / T[k]['actual'] - 1) * 100 for k in range(LAST - 7, LAST + 1)), 2))
    print('revenue per weighted jet, year totals:', {y: round(sum(BASE[k]['rev'] for k in range(y * 4, y * 4 + 4) if k in BASE) / sum(BASE[k]['L'] + 2.5 * BASE[k]['M'] for k in range(y * 4, y * 4 + 4) if k in BASE), 1) for y in range(2010, 2027)})
    import math
    print('chance of 31+ of 43 if the true rate is .7:', round(sum(math.comb(43, i) * .7 ** i * .3 ** (43 - i) for i in range(31, 44)), 2))
    print('\nSISTER TEST (commercial jets): leads on the true dates')
    A = {**DEL, **NEW}; P = {key(r['quarter']): r for r in rd(H.parent / 'c_embraer' / 'periods.csv')}; hardc = 'S_yearago'; w0 = w1 = n = 0; lo = []
    for k, r in P.items():
        a, f, h = float(r['actual']), float(r['form']), float(r[hardc]); good = abs(f - a) < abs(h - a); ld = (d(r['results_date'][:10]) - A.get(k, qend(k) + dt.timedelta(22))).days
        if OUT(k): n += 1; w0 += good; w1 += good and ld > 0
        lo.append((ld, lab(k), 'known' if k in A else 'assumed', (A[k] - qend(k)).days if k in A else 22))
    print(f'  outside 2020-23: {w0}/{n} as scored, {w1}/{n} on true dates; shortest leads {sorted(lo)[:6]}')
    late = [(x[1], x[3]) for x in lo if x[3] > 22]; print('  released later than day 22:', late, '; range of known days 2012-2025:', min(x[3] for x in lo if x[2] == 'known' and x[1] < '2026'), max(x[3] for x in lo if x[2] == 'known'))
