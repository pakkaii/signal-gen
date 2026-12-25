"""Scores frozen_choices.json. Inputs: expeditors.csv (first prints and year-ago columns), recast.csv (reprints of single quarters, if any), hints.csv (company numbers, if any),
data/oocl.csv and data/kn.csv (local only), data/ecb.csv (quarter averages, US$ per franc). Prints scores only; period by period goes to data/ (OOCL's and Kuehne+Nagel's tables must not be published)."""
import csv, math, pathlib, sys, datetime as dt
H = pathlib.Path(__file__).resolve().parent; T = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else H; D = T / 'data'
def rd(p): return list(csv.DictReader(open(p, encoding='utf-8'))) if p.exists() else []
def back(q, n):
    k = int(q[:4]) * 4 + int(q[5]) - 1 - n; return f'{k // 4}Q{k % 4 + 1}'
E = {r['quarter']: r for r in rd(T / 'expeditors.csv')}; O = {r['quarter']: {k: float(r[k]) for k in ('teu', 'rev', 'teu_long', 'rev_long')} | {'date': r['date']} for r in rd(D / 'oocl.csv')}
K = {r['quarter']: r for r in rd(D / 'kn.csv')}; FX = {r['quarter']: float(r['usd_per_chf']) for r in rd(D / 'ecb.csv')}
HINT = {r['quarter']: float(r['value']) for r in rd(T / 'hints.csv') if r.get('value')}
PR = {}                                     # every print of a quarter: (date, order, revenue, cost)
for q, r in E.items():
    PR.setdefault(q, []).append((r['release_date'], float(r['rev']), float(r['cost'])))
    if r['rev_yearago']: PR.setdefault(back(q, 4), []).append((r['release_date'], float(r['rev_yearago']), float(r['cost_yearago'])))
for r in rd(T / 'recast.csv'): PR.setdefault(r['quarter'], []).append((r['date'], float(r['rev']), float(r['cost'])))
def raw(q, day):
    v = [x for x in PR.get(q, []) if x[0] < day]; return max(v, key=lambda x: x[0]) if v else None
BRK = {}                                    # definition changed in the report of quarter t
for t, r in sorted(E.items()):
    o = raw(back(t, 4), r['release_date'])
    if o and r['rev_yearago']:
        a, b = float(r['rev_yearago']), float(r['cost_yearago'])
        if abs((a - b) / (o[1] - o[2]) - 1) > .01: BRK[t] = (r['release_date'], a / o[1], b / o[2])
def val(q, day):                            # revenue, cost of quarter q as known on the morning of 'day'
    x = raw(q, day)
    if not x: return None
    a, b = x[1], x[2]
    for t, (d, fa, fb) in BRK.items():
        if x[0] < d < day: a, b = a * fa, b * fb
    return a, b
def net(q, day): x = val(q, day); return x and x[0] - x[1]
P = lambda q: O[q]['rev_long'] / O[q]['teu_long']; V = lambda q: O[q]['teu_long'] / O[back(q, 1)]['teu_long']; PA = lambda q: O[q]['rev'] / O[q]['teu']; VA = lambda q: O[q]['teu'] / O[back(q, 1)]['teu']
def squeeze(t, day):
    a, c = val(back(t, 1), day); S = lambda q: (P(q) + P(back(q, 1))) / 2
    return (a * S(t) / S(back(t, 1)) - c * P(t) / P(back(t, 1))) / (a - c) - 1
def act(j, day):                            # growth pair (figure, base) for fitting, both as printed when j was reported
    if j in BRK: return None
    d = E[j]['release_date'] if j in E else None
    if j in E: return float(E[j]['rev']) - float(E[j]['cost']), net(back(j, 1), d)
    x = net(j, day); y = net(back(j, 1), day); return (x, y) if x and y else None    # 2012: from year-ago columns
def base(j, day):
    if j in E: return squeeze(j, E[j]['release_date'])
    return squeeze(j, day)
def fitb(t, day):
    n = d = 0; m = 0; j = '2012Q2'
    while j < t:
        a = act(j, day) if (j not in E or E[j]['release_date'] < day) else None
        if a and all(a): s = base(j, day); y = a[0] / a[1] / V(j) - 1; n += s * y; d += s * s; m += 1
        j = back(j, -1)
    return min(1, max(0, n / d)), m
def plain(t, day, price, vol):
    J = []; j = '2012Q3'
    while j < t:
        a = act(j, day) if (j not in E or E[j]['release_date'] < day) else None
        if a and all(a): J.append((j, math.log(a[0] / a[1]) - (math.log(vol(j)) if vol else 0)))
        j = back(j, -1)
    best = None
    for L in (0, 1, 2):
        g = lambda q: math.log(price(back(q, L)) / price(back(q, L + 1)))
        try: X = [(g(j), y) for j, y in J if back(j, L + 1) >= '2011Q4']
        except KeyError: continue
        k = sum(x * y for x, y in X) / sum(x * x for x, y in X); e = sum((y - k * x) ** 2 for x, y in X)
        if len(X) == len(J) and (best is None or e < best[0]): best = (e, L, k, g(t))
    return math.exp(best[2] * best[3]) * (vol(t) if vol else 1), best[1], best[2]
def kn(t, rel):
    r, p = K.get(t), K.get(back(t, 1))
    if not r or not p or not r['gp'] or not p['gp'] or not (r['date'] < rel and p['date'] < rel): return None
    f = float(r['restate'] or 1); a = float(r['gp']) - float(r['bought'] or 0); b = float(p['gp']) * f - float(p['bought'] or 0)
    return a * FX[t] / (b * FX[back(t, 1)]), r['date']
R = []
for t in sorted(E):
    if t < '2015Q1': continue
    rel = E[t]['release_date']; N = float(E[t]['rev']) - float(E[t]['cost']); od = O[t]['date']; r = {'quarter': t, 'actual': N, 'release': rel, 'oocl_date': od, 'break': t in BRK}
    B = kn(t, rel); day = max(od, B[1] if B else od); nd = (dt.date.fromisoformat(day) + dt.timedelta(1)).isoformat()
    if not od < rel: r['late'] = 1
    n1 = net(back(t, 1), nd); b, m = fitb(t, nd); s = squeeze(t, nd); r.update(b=b, fitted_on=m, s=s, lead=(dt.date.fromisoformat(rel) - dt.date.fromisoformat(day)).days, lead_oocl=(dt.date.fromisoformat(rel) - dt.date.fromisoformat(od)).days, kn_date=B[1] if B else '')
    F = {}; F['A alone'] = n1 * V(t) * min(2, max(.5, 1 + b * s)); F['B alone'] = n1 * B[0] if B else None
    F['MAIN'] = (F['A alone'] + F['B alone']) / 2 if B else F['A alone']; F['volume only'] = n1 * V(t)
    g = lambda i: net(back(t, i), nd)
    F['last quarter'] = n1; F['year ago'] = g(4); F['average of last four'] = sum(g(i) for i in (1, 2, 3, 4)) / 4; F['last plus last change'] = 2 * n1 - g(2)
    F['year ago x latest growth'] = g(4) * n1 / g(5) if g(5) else None; F['same quarter, two-year average'] = (g(4) + g(8)) / 2 if g(8) else None
    for nm, a in (('plain OOCL price', (PA, None)), ('plain OOCL price with boxes', (PA, VA)), ('plain long-route price with boxes', (P, V))):
        x, L, k = plain(t, nd, *a); F[nm] = n1 * x; r['lag ' + nm] = L; r['k ' + nm] = k
    if t in HINT: F["company's own number"] = HINT[t]
    r['F'] = F; r['last'] = n1; R.append(r)
OURS = ['MAIN', 'A alone', 'B alone', 'volume only']; RIV = ['last quarter', 'year ago', 'average of last four', 'last plus last change', 'year ago x latest growth', 'same quarter, two-year average', 'plain OOCL price', 'plain OOCL price with boxes', 'plain long-route price with boxes']
def miss(r, n):
    f = r['F'].get(n)
    if n in RIV and "company's own number" in r['F']: f = r['F']["company's own number"]     # a company number replaces every rival in that quarter
    return None if f is None else abs(f / r['actual'] - 1) * 100
def table(S, who='MAIN', show=True, rivals=None):
    S = [r for r in S if miss(r, who) is not None]; out = {}
    if not S: return None
    for n in rivals or RIV:
        if all(miss(r, n) is not None for r in S): out[n] = sum(miss(r, n) for r in S) / len(S)
    h = min(out, key=out.get); w = sum(miss(r, who) < miss(r, h) for r in S); me = sum(miss(r, who) for r in S) / len(S); l8 = S[-8:]; w8 = sum(miss(r, who) < miss(r, h) for r in l8)
    v = 'too few' if len(S) < 12 else 'worth building' if w >= .7 * len(S) and w8 >= 5 and me < out[h] else 'caution' if me <= .9 * out[h] and w >= .5 * len(S) else 'skip'
    dirn = sum((r['F'][who] - r['last']) * (r['actual'] - r['last']) > 0 for r in S)
    if show: print(f'  {who}: {len(S)} quarters, miss {me:.2f}%, hardest rival "{h}" {out[h]:.2f}%, won {w}, last 8 won {w8}, right direction {dirn} -> {v}')
    return dict(n=len(S), me=me, h=h, hm=out[h], w=w, w8=w8, v=v, out=out)
ex = lambda r: '2020Q1' <= r['quarter'] <= '2023Q4'
C = [r for r in R if not ex(r) and not r['break'] and not r.get('late')]
if __name__ == '__main__':
    print('definition changed in the reports of:', {k: [round(x, 4) for x in v[1:]] for k, v in BRK.items()}); print('company numbers used:', list(HINT))
    print('COUNTED'); a = table(C)
    for n, m in sorted(a['out'].items(), key=lambda x: x[1]): print(f'    rival {n}: {m:.2f}%, MAIN won {sum(miss(r, "MAIN") < miss(r, n) for r in C)} of {len(C)}')
    print('  without OOCL-based rivals:'); table(C, rivals=RIV[:6])
    print('SIDE VERSIONS (same quarters as each can be scored on)'); [table(C, n) for n in OURS[1:]]
    print('LAST 8 on their own'); table(C[-8:])
    print('2015 to 2019'); table([r for r in C if r['quarter'] < '2020']); print('2024 on'); table([r for r in C if r['quarter'] > '2023Q4'])
    print('2020 to 2023, not counted'); table([r for r in R if ex(r)])
    print('counted plus quarters left out for a changed definition'); table([r for r in R if not ex(r)])
    print('without 2026Q3 (seen by the idea agents)'); table([r for r in C if r['quarter'] != '2026Q3'])
    print('quarters with Kuehne+Nagel'); KQ = [r for r in C if r['F']['B alone']]; table(KQ); table(KQ, 'A alone'); print('quarters without'); table([r for r in C if not r['F']['B alone']])
    print('each quarter left out, whole rule each time:'); X = [(r['quarter'], table([x for x in C if x is not r], show=False)) for r in C]
    from collections import Counter
    print('  ', dict(Counter(x['v'] for _, x in X)), 'changed by:', [(q, x['v']) for q, x in X if x['v'] != a['v']])
    l = sorted(r['lead'] for r in C); lo = sorted(r['lead_oocl'] for r in C); print(f'lead of MAIN in days: shortest {l[0]}, middle {l[len(l) // 2]}, longest {l[-1]}; OOCL alone {lo[0]}, {lo[len(lo) // 2]}, {lo[-1]}')
    print('pass-through b: first', round(C[0]['b'], 2), 'last', round(C[-1]['b'], 2), 'fitted on', C[0]['fitted_on'], 'to', C[-1]['fitted_on'], 'quarters')
    print('lags chosen by the plain price rivals:', {n: dict(Counter(r['lag ' + n] for r in C)) for n in RIV[6:]})
    with open(D / 'periods.csv', 'w', newline='') as h:
        w = csv.writer(h); N = OURS + RIV; w.writerow(['quarter', 'actual', 'release', 'oocl_date', 'kn_date', 'lead', 'break', 'b', 's'] + N + ['miss ' + n for n in N])
        for r in R: w.writerow([r[k] for k in ('quarter', 'actual', 'release', 'oocl_date', 'kn_date', 'lead', 'break', 'b', 's')] + [r['F'].get(n) and round(r['F'][n]) for n in N] + [miss(r, n) and round(miss(r, n), 2) for n in N])
