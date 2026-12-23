"""After the first run (exploratory, cannot change the result): lift recomputed with separate code, the same for player counts, and a chance check for the run-up bump."""
import csv, collections, math, pathlib, random, statistics as st
H = pathlib.Path(__file__).resolve().parent; D = H.parent / 'f_steam_players'; n = lambda s: int(s[:4]) * 12 + int(s[5:7]); END = n('2026-10'); random.seed(7)
rd = lambda p: csv.DictReader(open(p, encoding='utf-8-sig')); R = collections.defaultdict(lambda: collections.defaultdict(float)); P = collections.defaultdict(lambda: collections.defaultdict(float))
for x in rd(D / 'reviews_monthly.csv'):
    if x['kind'] == 'base': R[x['appid']][n(x['month'])] += float(x['up'])
for x in rd(D / 'players_monthly.csv'): P[x['appid']][n(x['month'])] += float(x['avg_players'] or 0)
E = [dict(e, m=n(e['month']), old=e['older_apps'].split(';')) for e in rd(H / 'events.csv')]; ser = collections.defaultdict(set); [ser[a].add(e['m']) for e in E for a in e['old']]
first = {a: min(d) for a, d in R.items()}; av = lambda S, a, m, lo, hi: sum(S[a].get(m + i, 0) for i in range(lo, hi + 1)) / (hi - lo + 1)
def lift(S, m, old, lo, hi, floor):
    if m + hi > END: return None
    k = [a for a in old if a in S and first.get(a, 1e9) + 13 <= m and av(S, a, m, -12, -4) >= floor]
    if not k: return None
    c = [math.log(av(S, a, m, lo, hi) / av(S, a, m, -12, -4)) for a in S if a not in old and first.get(a, 1e9) + 24 <= m and not any(abs(m - z) <= 6 for z in ser[a]) and av(S, a, m, -12, -4) >= floor and av(S, a, m, lo, hi) > 0]
    return math.log(sum(av(S, a, m, lo, hi) for a in k) / sum(av(S, a, m, -12, -4) for a in k)) - st.median(c) if len(c) >= 5 else None
pc = lambda x: 'n/a' if x is None else f'{(math.exp(x) - 1) * 100:+.0f}%'
old = {r['event']: r['launch_lift_pct'] for r in rd(H / 'lift.csv')}; worst = 0; T = {}
for e in E:
    a = lift(R, e['m'], e['old'], 0, 2, 10); e['rev'] = a; e['ply'] = lift(P, e['m'], e['old'], 0, 2, 20); e['pre'] = lift(R, e['m'], e['old'], -3, -1, 10)
    if a is not None: worst = max(worst, abs((math.exp(a) - 1) * 100 - float(old[e['event']])))
    print(f"{e['class'][:9]:10}{e['event'][:32]:33} reviews {pc(a):>6}  players {pc(e['ply']):>6}  run-up {pc(e['pre']):>6}")
print(f'largest difference from lift.py: {worst:.2f} points'); S = [e for e in E if e['class'] == 'sequel']
for k, nm in (('rev', 'reviews at launch'), ('ply', 'players at launch'), ('pre', 'reviews in the 3 months before')):
    v = [e[k] for e in S if e[k] is not None]; print(f'sequels, {nm}: {len(v)} events, median {pc(st.median(v))}, above zero {sum(x > 0 for x in v)}')
use = [e for e in S if e['pre'] is not None]; pool = []
for e in use:
    c = [m for m in range(n('2013-06'), END - 2) if all(abs(m - y) >= 9 for a in e['old'] for y in ser[a])]; pool.append([x for x in (lift(R, m, e['old'], -3, -1, 10) for m in c) if x is not None])
real = st.median(e['pre'] for e in use); dr = [st.median(random.choice(v) for v in pool if v) for _ in range(2000)]; print(f'run-up chance check: real {pc(real)}, placebo median {pc(st.median(dr))}, share at least as large {sum(x >= real for x in dr) / 2000:.3f}')
