"""Side checks, written while the meter files were still arriving and run after the first score. They do not change the verdict."""
import datetime as dt, sys
from score import *
A = {q: num(q, "revenue_kcad") for q in Q}
end = lambda q: max(d for d, _, _ in H[q])
miss = lambda f, q: (f / A[q] - 1) * 100
print("1. The gap: reported less meter x price, thousand dollars, and per MWh")
for q in Q:
    g = A[q] - main(q); print(f"  {q} {g:8.0f}  {g * 1000 / meter(q):6.2f} a MWh  {g / A[q] * 100:5.1f}%   must-run printed: {C[q]['mustrun_kcad'] or '-'}   metered/printed output {meter(q) / num(q, 'mwh'):.5f}")
def early(q, n):
    """last n days of the quarter without a meter row: output of the 14 days before them, per hour, x the true prices (prices are out at once)"""
    e = end(q); cut = e - dt.timedelta(n); k = [(d, p, m or 0) for d, p, m in H[q] if d <= cut]
    last = [m for d, _, m in k if d > cut - dt.timedelta(14)]; g = sum(last) / len(last)
    return (sum(p * m for _, p, m in k) + sum(p * g for d, p, _ in H[q] if d > cut)) / 1000
hard = min(rivals(Q[0]), key=lambda k: sum(abs(miss(rivals(q)[k], q)) for q in Q)) if "fast" not in sys.argv else "out"
R = {q: rivals(q)[hard] for q in Q}
print(f"\n2. Forecast on day 5 after the quarter ends, last days without a meter row filled in (rival: {hard})")
for n in (0, 7, 14, 31):
    f = {q: early(q, n) if n else main(q) for q in Q}; print(f"  {n:2d} days missing: miss {sum(abs(miss(f[q], q)) for q in Q) / len(Q):5.2f}%, wins {sum(abs(miss(f[q], q)) < abs(miss(R[q], q)) for q in Q)} of {len(Q)}")
print("\n3. Stops of 3 days or more seen in the meter (daily output under 5 MW on average)")
for q in Q:
    day = {}
    for d, _, m in H[q]: day.setdefault(d, []).append(m or 0)
    off = [d for d in sorted(day) if sum(day[d]) / len(day[d]) < 5]; runs = []
    for d in off:
        if runs and d - runs[-1][1] == dt.timedelta(1): runs[-1][1] = d
        else: runs.append([d, d])
    print(" ", q, "days off:", len(off), "|", ", ".join(f"{a:%d %b} to {b:%d %b}" for a, b in runs if (b - a).days >= 2) or "none that long")
print("\n4. Leave one quarter out: wins of 16, our miss, rival's miss")
for x in Q:
    S = [q for q in Q if q != x]; print(f"  without {x}: {sum(abs(miss(main(q), q)) < abs(miss(R[q], q)) for q in S)}  {sum(abs(miss(main(q), q)) for q in S) / 16:.2f}  {sum(abs(miss(R[q], q)) for q in S) / 16:.2f}")
print("\n5. The hardest rival with the must-run pay printed for the same quarter added (not in print on the forecast day; shows what must-run pay does to both sides)")
print("  our miss with it: %.2f%%" % (sum(abs(miss(main(q) + (num(q, 'mustrun_kcad') or 0), q)) for q in Q) / len(Q)))
