"""Checks made after the first score. They change nothing in it. Usage: checks.py > out_checks.txt"""
import datetime as dt, math, pathlib, statistics as st, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.stdout.reconfigure(encoding='utf-8')
from score import *
M = list(range(FIRST, LAST + 1)); miss = lambda f, ms=M: 100 * st.mean(abs(f[m] / O[m] - 1) for m in ms)
won = lambda a, b, ms=M: sum(abs(a[m] - O[m]) < abs(b[m] - O[m]) for m in ms)
main = {}
for m in M:                                       # the main formula, written a second time from scratch
    c = P[m] - dt.timedelta(days=5)
    def f(t, k):
        g = sum(O[t - j] for j in (1, 2, 3)) / sum(O[t - 12 - j] * (W[t - j] / W[t - 12 - j]) ** k for j in (1, 2, 3))
        return O[t - 12] * (W[t] / W[t - 12]) ** k * g
    past = [t for t in range(mi('2021-10'), m) if P[t] <= c]
    k = min((x / 20 for x in range(81)), key=lambda k: sum(math.log(O[t] / f(t, k)) ** 2 for t in past)); main[m] = f(m, k)
print('1. Main formula rewritten: miss %.2f' % miss(main))
RV = {}
for m in M:
    for n, v in rivals(m)[0].items(): RV.setdefault(n, {})[m] = v
print('\n2. Grade against each of the five best forecasts without wind')
for n in sorted(RV, key=lambda n: miss(RV[n]))[:5]:
    r = RV[n]; print('  %-92s won %d, miss %.0f%% smaller, last 8 won %d' % (n, won(main, r), 100 * (1 - miss(main) / miss(r)), won(main, r, M[-8:])))
print('\n3. Obvious mixes not named beforehand (the verdict would fall to skip if one missed by less than %.2f)' % (miss(main) / .9))
S_ = lambda m, n: sum(O[m - j] for j in range(1, n + 1)); a3 = lambda m: (O[m - 12] + O[m - 24] + O[m - 36]) / 3; a2 = lambda m: (O[m - 12] + O[m - 24]) / 2
X = {'average of 3 years x growth of last 6': lambda m: st.mean(O[m - 12 * y] * S_(m, 6) / S_(m - 12 * y, 6) for y in (1, 2, 3)) if m - 42 >= mi('2020-07') else None,
 'average of 3 years x (growth of 12 v the year before)': lambda m: a3(m) * S_(m, 12) / S_(m - 12, 12),
 'half average of 3 years, half last year x growth of 12': lambda m: (a3(m) + RV['last year x growth of last 12'][m]) / 2,
 'half average of 3 years, half average of 3 years x growth of 3': lambda m: (a3(m) + RV['average of 3 years x growth of last 3'][m]) / 2,
 'average of 3 years, each weighted 3-2-1': lambda m: (3 * O[m - 12] + 2 * O[m - 24] + O[m - 36]) / 6,
 'Longyuan x extra growth, else average of 3 years': lambda m: RV['Longyuan Hebei growth x our extra growth this year, else average of 2 years x growth of 12'][m] if rivals(m)[1] else a3(m),
 'Longyuan x extra growth, else average of 3 years x growth of last 3': lambda m: RV['Longyuan Hebei growth x our extra growth this year, else average of 2 years x growth of 12'][m] if rivals(m)[1] else RV['average of 3 years x growth of last 3'][m],
 'half of the line above, half average of 3 years': lambda m: ((RV['Longyuan Hebei growth x our extra growth this year, else average of 2 years x growth of 12'][m] if rivals(m)[1] else RV['average of 3 years x growth of last 3'][m]) + a3(m)) / 2}
for n, f in X.items():
    r = {m: f(m) for m in M}
    if all(r.values()): print('  %-70s miss %.2f, main won %d, main miss %.0f%% smaller, last 8 miss %.2f' % (n, miss(r), won(main, r), 100 * (1 - miss(main) / miss(r)), miss(r, M[-8:])))
    else: print('  %-70s not possible for every month' % n)
print('\n4. Does the wind see the farms? yearly change in output against yearly change in the index (logs)')
for t, ms in (('counted', M), ('2024', M[:12]), ('2025', M[12:24]), ('2026', M[24:]), ('Aug 2021 to 2023', range(mi('2021-08'), FIRST))):
    x = [math.log(W[m] / W[m - 12]) for m in ms]; y = [math.log(O[m] / O[m - 12]) for m in ms]; print('  %-18s correlation %.2f, months %d' % (t, st.correlation(x, y), len(x)))
print('\n5. Lead: days from the wind being complete (month end + 2) to the notice')
end = lambda m: dt.date((m + 1) // 12, (m + 1) % 12 + 1, 1) - dt.timedelta(days=1); d = {m: (P[m] - end(m)).days - 2 for m in M}
for t, ms in (('ordinary months', [m for m in M if m % 3 != 2]), ('quarter-end months', [m for m in M if m % 3 == 2])): v = sorted(d[m] for m in ms); print('  %-20s %d to %d, middle %s' % (t, v[0], v[-1], st.median(v)))
print('\n6. Misses over 15%:', [(pm(m), '%+.0f%%' % (100 * (main[m] / O[m] - 1))) for m in M if abs(main[m] / O[m] - 1) > .15]); e = [main[m] / O[m] - 1 for m in M]
print('  forecasts too high: %d of 35; average signed miss %+.1f%%; last 8 %+.1f%%' % (sum(x > 0 for x in e), 100 * st.mean(e), 100 * st.mean(e[-8:])))
hard = RV['Longyuan Hebei growth x our extra growth this year, else average of 2 years x growth of 12']
for t in ('2024-02', '2026-08', '2026-10'): ms = [m for m in M if pm(m) != t]; print('  without %s: won %d of 34, miss %.2f v %.2f' % (t, won(main, hard, ms), miss(main, ms), miss(hard, ms)))
print('\n7. Quarters 2024 on, sum of the three monthly forecasts, for scale:')
Q = [m for m in M if m % 3 == 2]; print('  miss %.2f v %.2f over %d quarters' % tuple([100 * st.mean(abs(sum(f[m - j] for j in range(3)) / sum(O[m - j] for j in range(3)) - 1) for m in Q) for f in (main, hard)] + [len(Q)]))
print('\n8. Main and hardest averaged: miss %.2f; side version two years as base, against the hardest: see out_first.txt' % miss({m: (main[m] + hard[m]) / 2 for m in M}))
