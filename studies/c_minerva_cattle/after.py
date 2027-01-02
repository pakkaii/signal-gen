"""Checks made after the first score. None changes the verdict. Averages only, nothing by quarter."""
import json, re, sys
from inputs import cattle, OWN
from score import build, prev, rivals, mean
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
own, nat, full, A, R, PY = build()
qs = [q for q in sorted(full) if (2019, 2) <= q <= (2026, 3)]; cnt = [q for q in qs if not 2020 <= q[0] <= 2023]; mid = [q for q in qs if q not in cnt]
gap = lambda Q: [1000 * abs(own[q] - A[q]) for q in Q]
print(f"1. Plain sum of the state's count against the company's figure, counted quarters: average gap {mean(gap(cnt)):.1f} head, largest {max(gap(cnt)):.0f} head")
print(f"   2020 to 2023: {sum(g < 50 for g in gap(mid))} of {len(mid)} quarters within 50 head; the other(s) off by more than 10%: {sum(abs(own[q]/A[q]-1) > .1 for q in mid)}")
print(f"2. Quarters whose company figure comes from a workbook issued at the time, or later but before this test: from 2024 {sum(q[0] >= 2024 for q in cnt)}; quarters of 2019, known by country only from a later workbook: {sum(q[0] == 2019 for q in cnt)}")
print(f"   without the three quarters of 2026 (weekly PDF): {sum(q[0] < 2026 for q in cnt)} quarters left, under the minimum of 12; same for leaving out 2019: {sum(q[0] > 2019 for q in cnt)}")
# 3. only the first two months of the quarter known; the third is put at their average. Monthly file, so 2019 to 2025
M = {}
for y, m, n, h in cattle():
    if any(re.search(p, n, re.I) and (y, m) >= s for p, s in OWN): M[y, m] = M.get((y, m), 0) + h / 1000
two = [q for q in cnt if q[0] < 2026]
e = [100 * abs(1.5 * (M.get((q[0], 3*q[1]-2), 0) + M.get((q[0], 3*q[1]-1), 0)) / A[q] - 1) for q in two]
rv = {}
for q in two:
    for k, v in rivals(A, q).items(): rv.setdefault(k, []).append(100 * abs(v / A[q] - 1))
b = min(rv, key=lambda k: mean(rv[k]))
print(f"3. With two of the three months only ({len(two)} quarters, named after the score, no verdict): {mean(e):.1f}% against {mean(rv[b]):.1f}% for the hardest simple forecast, closer in {sum(x < y for x, y in zip(e, rv[b]))}")
