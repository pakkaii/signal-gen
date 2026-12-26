"""Checks after the score. None of them can change the verdict."""
import datetime as dt, random, subprocess, sys
import score as s
C = s.counted; H = s.hard; T = s.T
print("1. Last months missing (frozen file)")
for d in (1, 2):
    o = subprocess.run([sys.executable, "-X", "utf8", "score.py", str(d)], capture_output=True).stdout.decode("utf8").splitlines()
    print("  drop", d, "|", o[0])
    i = next(k for k, l in enumerate(o) if l.startswith("== COUNTED"))
    for l in o[i + 1:i + 25]:
        if l.startswith("=="): break
        if "MAIN against" in l or "last_x_fare " in l or "S2 against" in l: print("    ", l.strip())
print("\n2. Against rivals that do not use the passenger count of the half")
for k in ("last_half", "last_x_fare", "year_ago_x_fare", "year_ago_x_last_passenger_growth_x_fare", "half_and_half"):
    for n, X in (("counted", C), ("last 8", C[-8:]), ("Jan-Jun", [h for h in C if h[5] == "1"]), ("Jul-Dec", [h for h in C if h[5] == "2"])):
        X = [h for h in X if k in s.F[h]]; print(f"  {k:40s} {n:8s} n={len(X)} MAIN {s.avg(X, 'MAIN'):.2f}% v {s.avg(X, k):.2f}%, won {s.won(X, 'MAIN', k)}")
print("\n3. Operators apart (miss of MAIN's two halves and of last half x fare)")
for op in s.OP:
    m = []; q = []
    for h in C:
        L = s.back(h, 1); v = s.VIN[h]["vintage"]; n = int(s.VIN[h]["months_used"]); b = s.R[L][op] * s.level(h, op) / s.level(L, op)
        m.append((b * s.pax(h, op, v, n) / s.pax(L, op, v) / s.R[h][op] - 1) * 100); q.append(abs(b / s.R[h][op] - 1) * 100)
    print(" ", op, f"average miss {sum(map(abs, m)) / len(m):.2f}%, last half x fare {sum(q) / len(q):.2f}%;", " ".join(f"{h}:{x:+.1f}" for h, x in zip(C, m)))
print("\n4. Lean (+ = too high): ", {n: (sum(s.F[h]["MAIN"] > T(h) for h in X), len(X)) for n, X in (("Jan-Jun", [h for h in C if h[5] == "1"]), ("Jul-Dec", [h for h in C if h[5] == "2"]))})
print("\n5. June filled v June known (January to June halves): share of the miss that comes from the missing month")
for h in C:
    if h[5] == "1":
        v = "today" if h == "2026H1" or s.VIN[h]["vintage"] != "20200317-1741" else "20200317-1741"
        print(" ", h, " ".join(f"{op} {(s.pax(h, op, v, 5) / s.pax(h, op, v) - 1) * 100:+.2f}%" for op in s.OP))
print("\n6. Joint cross-harbour routes, 20 January 2019: MAIN and the rival raised by 6.3% x KMB's cross-harbour revenue share (journeys count 2), a ceiling because not all cross-harbour routes are joint")
x = sum(s.PAX["cross", "KMB", m] for m in s.months("2019H1")) / s.pax("2019H1", "KMB", "today"); w = 2 * x / (1 + x); st = 0.063 * w * 162 / 181
print(f"  cross-harbour journeys {x * 100:.1f}% of KMB's, step {st * 100:.2f}% of KMB revenue in January to June 2019;", {k: f"{(s.F['2019H1'][k] * (1 + st * .92) / T('2019H1') - 1) * 100:+.2f}%" for k in ("MAIN", H)})
print("\n7. Without the halves touched by the restated 2016 (2016H2 to 2018H1):")
X = [h for h in C if not "2016H2" <= h <= "2018H1"]; print(f"  MAIN {s.avg(X, 'MAIN'):.2f}% v {s.avg(X, H):.2f}%, won {s.won(X, 'MAIN', H)} of {len(X)}")
print("\n8. Size of the figure's own moves: average change on the last half", f"{sum(abs(T(h) / T(s.back(h, 1)) - 1) for h in C) / len(C) * 100:.2f}%", "| MAIN on the right side of last half x fare:", sum((s.F[h]["MAIN"] > s.F[h]["last_x_fare"]) == (T(h) > s.F[h]["last_x_fare"]) for h in C), "of", len(C))
print("\n9. Beat both the hardest rival and every rival:", sum(all(s.miss(h, "MAIN") < s.miss(h, k) for k in s.RIV if k in s.F[h]) for h in C), "halves")
print("\n10. How far MAIN and the hardest rival differ:", f"{sum(abs(s.F[h]['MAIN'] / s.F[h][H] - 1) for h in C) / len(C) * 100:.2f}% on average")
