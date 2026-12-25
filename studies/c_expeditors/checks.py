"""Looked at AFTER the first score (hindsight): is the plain OOCL rival itself useful, what one odd quarter does, Kuehne+Nagel's purchase, and the next forecast. Prints scores only."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.argv = sys.argv[:1]
import score as S
NAMED = S.RIV[:6]; ALL = {r['quarter']: r for r in S.R}
def line(n, Q, who):
    x = S.table(Q, who, show=False, rivals=NAMED); print(f"  {n}: {x['n']} quarters, miss {x['me']:.2f}% against {x['hm']:.2f}% ({x['h']}), won {x['w']}, last 8 won {x['w8']} -> {x['v']}"); return x
C = S.C
for who in ('plain OOCL price with boxes', 'plain OOCL price', 'plain long-route price with boxes'):
    print('HINDSIGHT, simple OOCL formula against forecasts without OOCL:', who)
    line('counted', C, who); line('2015-2019', [r for r in C if r['quarter'] < '2020'], who); line('2024 on', [r for r in C if r['quarter'] > '2023'], who); line('2020-2023', [r for r in S.R if S.ex(r)], who); line('without 2026Q3', [r for r in C if r['quarter'] != '2026Q3'], who)
    L = [(r['quarter'], S.table([x for x in C if x is not r], who, show=False, rivals=NAMED)['v']) for r in C]; print('   each left out:', {v: sum(1 for _, y in L if y == v) for v in {y for _, y in L}})
print('MAIN without the quarter of the IMC purchase (2025Q1):'); S.table([r for r in C if r['quarter'] != '2025Q1'])
print('MAIN without 2024Q3:'); S.table([r for r in C if r['quarter'] != '2024Q3'])
print('MAIN, all 47 quarters:'); S.table(S.R)
print('MAIN by quarter of the year, average miss against the hardest rival:')
for n in '1234':
    Q = [r for r in C if r['quarter'][5] == n]; print('   Q' + n, len(Q), round(sum(S.miss(r, 'MAIN') for r in Q) / len(Q), 1), round(sum(S.miss(r, 'plain OOCL price with boxes') for r in Q) / len(Q), 1))
l = lambda a, b: sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))
Q = [r for r in C]; m = lambda v: [x - sum(v) / len(v) for x in v]
for n in ('MAIN', 'B alone', 'plain OOCL price with boxes'):
    q = [r for r in Q if r['F'][n]]; print(f'  link between forecast and true change on last quarter, {n}: {l(m([math.log(r["F"][n] / r["last"]) for r in q]), m([math.log(r["actual"] / r["last"]) for r in q])):.2f} on {len(q)}')
day = '2026-12-27'; t = '2026Q4'; J = []
for nm, pr, vol in (('plain OOCL price', S.PA, None), ('with boxes', S.PA, S.VA)):
    S.O[t] = dict(S.O['2026Q3'])                    # placeholder so the function runs; only the chosen lag is printed
    x, L, k = S.plain(t, day, pr, vol); print('next quarter:', nm, 'lag chosen', L, 'slope', round(k, 2), '-> forecast from known quarters' if L and not vol else '-> needs the coming OOCL notice', round(S.net('2026Q3', day) * x) if L and not vol else '')
g = lambda n: S.net(S.back(t, n), day); print('next quarter simple forecasts, US$ thousand: last', g(1), 'year ago', g(4), 'average of four', sum(g(i) for i in (1, 2, 3, 4)) / 4)
