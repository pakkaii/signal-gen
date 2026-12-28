"""Checks after the score (never decide). Changes one input at a time in memory and scores again; prints scores only."""
import copy, csv, json, score as s
from statistics import mean
V = json.load(open('data/check_values.json'))  # single company figures, kept local
CNT = [q for q in s.quarters('2018Q1', '2026Q3') if not '2020' <= q[:4] <= '2023']
F0, S0, G0 = copy.deepcopy(s.F), copy.deepcopy(s.S), copy.deepcopy(s.G)
def reset():
    for a, b in ((s.F, F0), (s.S, S0), (s.G, G0)): a.clear(); a.update(copy.deepcopy(b))
def show(t, Q=CNT, fc=None):
    f = fc or {q: s.model(q, s.P) for q in Q}; R = {q: s.rivals(q) for q in Q}
    names = [k for k in R[Q[0]] if all(R[q][k] is not None for q in Q)]
    for m in (1, 2):
        h = min(names, key=lambda k: mean(s.misses({q: R[q][k] for q in Q}, Q, m)))
        s.line(f'{t}, m{m} [{h}]', s.grade(s.misses(f, Q, m), s.misses({q: R[q][h] for q in Q}, Q, m)))
show('as scored')
# 1 independent recomputation of the main formula, from the files, with other code
rows = {r['q']: r for r in csv.DictReader(open('data/signals.csv'))}; figs = {r['q']: r for r in csv.DictReader(open('data/figures.csv'))}
order = sorted(rows); worst = 0
for q in CNT:
    k = order.index(q); prev = order[k - 4:k]; r = rows[q]; cad = figs[q]['cur'] == 'CAD'
    own = r['sold'] != '' and sum(1 for i in prev if rows[i]['sold'] or rows[i]['sold_later']) >= 2
    t = lambda i: float(rows[i]['sold'] or rows[i]['sold_later'] or 0) if own else float(rows[i]['kg']) / 1000
    d = lambda i: float(rows[i]['fob']) / float(rows[i]['kg']) * (float(rows[i]['fx']) if cad else 1)
    num = den = 0
    for i in prev:
        v = figs[i]['sales'] or (figs[f'{int(i[:4]) + 1}{i[4:]}']['sales_ya'] if figs[f'{int(i[:4]) + 1}{i[4:]}']['release'] <= s.fdate(q) else figs[i]['revenue'])
        num += float(v); den += t(i) * d(i)
    mine = (float(r['sold']) if own else t(q)) * d(q) * num / den
    worst = max(worst, abs(mine / s.model(q, s.P) - 1))
print(f'independent recomputation, largest difference: {worst:.2e}')
# 2 one change at a time
s.S['2024Q4']['sold'] = str(V['sold_q4_2024']); show('Oct-Dec 2024 without the 1,200 t'); reset()
s.S['2024Q4']['sold'] = str(V['sold_q4_2024']); show('same, that quarter left out', [q for q in CNT if q != '2024Q4']); reset()
def corrected():
    f = {}
    for q in CNT:
        reset(); own = s.S[q]['sold']
        for i in s.S:
            if i < q and i in s.F and s.F[i]['release'] <= s.fdate(q) and s.S[i]['sold_later'] and s.S[i]['sold']: s.S[i]['sold'] = s.S[i]['sold_later']
        f[q] = s.model(q, s.P)
    reset(); return f
show('later ratios with corrected tonnes', fc=corrected())
s.F['2018Q1']['sales'] = str(V['sales_q1_2018'])
show('Jan-Mar 2018 at its later value in ratios', [q for q in CNT if q != '2018Q1']); reset()
s.G['2025Q2']['tonnes'] = str((V['guide_2025'] - V['sold_to_q1']) / 3); s.G['2025Q3']['tonnes'] = str((V['guide_2025'] - V['sold_to_q2']) / 2); s.G['2025Q4']['tonnes'] = str(V['guide_2025'] - V['sold_to_q3'])
show('2025 guidance: what is left of the cut range'); reset()
show('export version in every quarter', fc=(lambda: [s.S[q].update(sold='') for q in s.S] and {q: s.model(q, s.P) for q in CNT})()); reset()
show('2024-26 quarters with own tonnes only', [q for q in CNT if q > '2024' and S0[q]['sold']])
# 3 how much is tonnes, how much is price (all against the same hardest forecast)
for n in (1, 2, 4):
    print(f'ratio over {n} quarters')
    for t, p in (('customs price', s.P), ('no price', s.ONE), ('European price', s.BM)): show('   ' + t, fc={q: s.model(q, p, n) for q in CNT})
# 4 size of the miss per quarter, as shares only
for q in CNT:
    f = s.model(q, s.P); a = s.actual(q); print(q, f'{f / a - 1:+.0%}', 'own tonnes' if s.use_sold(q) else 'exports', end='; ')
print()
