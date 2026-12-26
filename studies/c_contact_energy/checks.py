"""Looks made AFTER the first score. Nothing here can change the verdict upward. Reads the same inputs as score.py."""
import csv, datetime as dt, statistics as st, sys
sys.path.insert(0, "."); import score as s
P = [f"{y}H{h}" for y in range(2016, 2027) for h in (1, 2)]; F = {}; A = {}
for p in P:
    f, a = s.forecasts(p), s.actual(p)
    if f and a: F[p], A[p] = f, a
C = [p for p in F if not 2020 <= s.ends(p) <= 2023]; miss = lambda x, p, a=None: abs(x / (a or A[p][1]) - 1) * 100
M = {p: miss(F[p]["MAIN"], p) for p in C}; HARD = "r_g_share|avg_two_years"
print("1. every one of the grade A rivals: fewest wins for MAIN, overall and in the last 8")
R = sorted({k for p in C for k in F[p] if k.startswith("r_") and all(k in F[q] for q in C)}); L8 = C[-8:]
w = {k: (sum(M[p] < miss(F[p][k], p) for p in C), sum(M[p] < miss(F[p][k], p) for p in L8), sum(miss(F[p][k], p) for p in C) / 13) for k in R}
print("  rivals", len(R), " fewest wins", min(v[0] for v in w.values()), " fewest in last 8", min(v[1] for v in w.values()), " smallest miss", round(min(v[2] for v in w.values()), 2))
for k, v in sorted(w.items(), key=lambda x: x[1])[:6]: print("   ", k, v[0], v[1], round(v[2], 2))
print("2. rivals not named beforehand")
fd = {p: s.fdate(p) for p in C}; m = lambda q, p: s.past(q, fd[p], s.tag(p))
def x(name, fn):
    v = {p: fn(p) for p in C}; ok = [p for p in C if v[p]]
    print(f"   {name:58s} n={len(ok):2d} {sum(miss(v[p], p) for p in ok) / len(ok):6.2f}%  MAIN won {sum(M[p] < miss(v[p], p) for p in ok)}")
    def g(p): return F[p]["x_g_share"] if "x_g_share" in F[p] else v[p]
    if len(ok) == 13: print(f"   {'  the same, guidance put in where in print':58s} n=13 {sum(miss(g(p), p) for p in C) / 13:6.2f}%  MAIN won {sum(M[p] < miss(g(p), p) for p in C)}")
x("average of the last four halves", lambda p: (lambda z: sum(z) / 4 if all(z) else None)([m(s.back(p, i), p) for i in range(1, 5)]))
x("average of the last three halves", lambda p: (lambda z: sum(z) / 3 if all(z) else None)([m(s.back(p, i), p) for i in range(1, 4)]))
x("year ago + 1/3 of (last half - year ago)", lambda p: m(s.back(p, 2), p) * 2 / 3 + m(s.back(p), p) / 3)
def lo(p):
    a, b = s.table(p, "own"), s.table(s.back(p), "own"); return m(s.back(p), p) * a["gen"] / b["gen"] if b else None
x("last half x change in Contact's output", lo)
print("3. guidance or year ago, whichever turned out closer (needs hindsight)")
best = {p: min([miss(F[p]["r_year_ago"], p)] + [miss(F[p][k], p) for k in ("x_g_mid", "x_g_share", "x_g_half") if k in F[p]]) for p in C}
print("   miss", round(sum(best.values()) / 13, 2), " MAIN won", sum(M[p] < best[p] for p in C), "last 8", sum(M[p] < best[p] for p in L8))
print("4. write-offs ($9m) moved out of the half to December 2023")
f = F["2025H1"]["MAIN"] + 9; print(f"   2025H1 with the later base (334, not 325): MAIN {(f / A['2025H1'][1] - 1) * 100:+.1f}%")
print(f"   2024H2 with 334 taken off the year: figure 329, MAIN {(F['2024H2']['MAIN'] / 329 - 1) * 100:+.1f}%, hardest rival {(F['2024H2'][HARD] / 329 - 1) * 100:+.1f}%")
print("5. MAIN against each shorter form, grades"); 
for k in s.B:
    ww = sum(M[p] < miss(F[p][k], p) for p in C); w8 = sum(M[p] < miss(F[p][k], p) for p in L8); a, b = sum(M.values()) / 13, sum(miss(F[p][k], p) for p in C) / 13
    print(f"   {k:28s} won {ww}, last 8 {w8}, {a:.2f}% v {b:.2f}% ->", "worth building" if ww >= 9.1 and w8 >= 5 and a < b else "build with caution" if a <= .9 * b and ww >= 6.5 else "skip")
print("   forms against the hardest rival:", {k: (sum(miss(F[p][k], p) < miss(F[p][HARD], p) for p in C), sum(miss(F[p][k], p) < miss(F[p][HARD], p) for p in L8)) for k in s.B})
print("6. forecast in $m, side of year ago, side of guidance")
print("   MAIN average miss $m", round(sum(abs(F[p]["MAIN"] - A[p][1]) for p in C) / 13, 1), " too high in", sum(F[p]["MAIN"] > A[p][1] for p in C), "of 13")
print("   right side of year ago", sum((F[p]["MAIN"] > F[p]["r_year_ago"]) == (A[p][1] > F[p]["r_year_ago"]) for p in C), "of 13")
gp = [p for p in C if "x_g_share" in F[p]]; print("   right side of guidance (g_mid)", sum((F[p]["MAIN"] > F[p]["x_g_mid"]) == (A[p][1] > F[p]["x_g_mid"]) for p in gp), "of", len(gp))
big = sorted(C, key=lambda p: -abs(A[p][1] / F[p]["r_year_ago"] - 1))[:4]; print("   four biggest moves", big, "MAIN", round(sum(M[p] for p in big) / 4, 2), "% rival", round(sum(miss(F[p][HARD], p) for p in big) / 4, 2), "%")
gap = {p: (A[p][1] - F[p]["S3_plain_sum"]) for p in F}; print("   reported less plain sum, $m:", {p: round(v) for p, v in gap.items()})
print("   lead: middle", st.median((A[p][0] - fd[p]).days for p in C), "shortest", min((A[p][0] - fd[p]).days for p in C))
print("7. averages of recent halves with each guidance reading put in (found after the score)")
for nm, k in (("four", 4), ("three", 3)):
    v = {p: sum(m(s.back(p, i), p) for i in range(1, k + 1)) / k for p in C}
    for g in ("x_g_share", "x_g_half", "x_g_mid", "x_g_normal", "x_g_beat"):
        q = {p: F[p][g] if g in F[p] else v[p] for p in C}; e = {p: miss(q[p], p) for p in C}
        print(f"   {nm} halves, {g[2:]:9s} {sum(e.values()) / 13:5.2f}%  MAIN won {sum(M[p] < e[p] for p in C)}, last 8 {sum(M[p] < e[p] for p in L8)}, lost {[p for p in C if M[p] >= e[p]]}")
