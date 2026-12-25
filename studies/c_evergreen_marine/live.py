"""Today's sums for October to December 2026 (results due about 12 March 2027). Not frozen as a live test: the verdict is skip.
December revenue is not out: it is set to the average of October and November (exchange's open monthly file, seen 24 Dec 2026)."""
import datetime as dt, math, score as s
M = {'evergreen': (53603471, 50725244), 'wan_hai': (23441009, 23131581), 'yang_ming': (21044122, 21170292)}
p, l = '2026Q4', '2026Q3'; sh = s.share(s.fdate(p)); fuel = 1 + sh * (s.P(p) / s.P(l) - 1); fx = s.X[p] / s.X[l]
print(f'oil {s.P(l):.2f} to {s.P(p):.2f}, fuel share {sh:.2f}, dollar {s.X[l]:.3f} to {s.X[p]:.3f}')
for co, (o, n) in M.items():
    f = s.FIG[co]; g = lambda q: f.get(q, {}).get('first print') or f.get(q, {}).get('year-ago column'); Rl, Cl = f[l]['first print'][:2]
    a = [(math.log(g(q)[0] / g(s.back(q))[0]), math.log(g(q)[1] / g(s.back(q))[1])) for q in sorted(f) if g(q) and g(s.back(q))]; b = s.slope(a)
    for k in (0.9, 1, 1.1):
        R = o + n + k * (o + n) / 2; print(co, f'December x{k}: revenue {R / 1e6:.1f} bn, MAIN {100 * (1 - Cl * fuel * fx / R):.1f}, part_moving {100 * (1 - Cl * (R / Rl) ** b / R):.1f} (b {b:.2f}), obvious {100 * (1 - Cl / R):.1f}, last quarter {100 * (1 - Cl / Rl):.1f}')
F = s.run('wan_hai'); ps = [p for p in F if p > '2023Q4']; e = lambda q, n: abs(F[q][n] - F[q]['actual'])
print('wan_hai, 2024 on, main against part_moving:', len(ps), sum(e(q, 'MAIN') < e(q, 'part_moving') for q in ps), 'last 8:', sum(e(q, 'MAIN') < e(q, 'part_moving') for q in ps[-8:]))
