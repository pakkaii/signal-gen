"""Written AFTER the first score was seen. Explains the result; it cannot change the verdict."""
import csv
import math

import later_checks as c                                     # prints its own lines first; those are cut off by the caller
import score as s

M, QS = c.M, c.QS
print("=== AFTER THE SCORE ===")
# 1. main formula again with separate code, straight from the two tables
T = {r["quarter"]: float(r["sh_a_sum"]) + float(r["sz_a_sum"]) for r in csv.DictReader(open("turnover_quarters.csv"))}
diff = 0
for q in QS:
    cut = c.five(q).isoformat()
    v = {}
    for r in sorted((r for r in csv.DictReader(open("prints.csv", encoding="utf-8")) if r["kind"] == "net" and r["printed"] <= cut), key=lambda r: r["printed"]):
        v[r["period"]] = float(r["value"])
    p = s.back(q, 1)
    y, n = p[:4], p[5]
    last = {"1": lambda: v[y + "Q1"], "2": lambda: v[y + "H1"] - v[y + "Q1"],
            "3": lambda: v[y + "Q3"] if y + "Q3" in v else v[y + "M9"] - v[y + "H1"], "4": lambda: v[y + "FY"] - v[y + "M9"]}[n]()
    diff += abs(last * T[q] / T[p] - c.O[q]) > .01
print("main formula worked out again with separate code: forecasts that differ", diff, "of", len(QS))

# 2. how far do fees follow turnover?
x = [math.log(T[q] / T[s.back(q, 1)]) for q in QS]
z = [math.log(M.A[q] / M.fee(s.back(q, 1), c.five(q))) for q in QS]
mx, mz = sum(x) / len(x), sum(z) / len(z)
b = sum((i - mx) * (j - mz) for i, j in zip(x, z)) / sum((i - mx) ** 2 for i in x)
rr = sum((i - mx) * (j - mz) for i, j in zip(x, z)) / math.sqrt(sum((i - mx) ** 2 for i in x) * sum((j - mz) ** 2 for j in z))
print(f"a 10% change in turnover went with a {b * 10:.1f}% change in fees; correlation {rr:.2f}")

# 3. the half-and-half side version S2 against everything, with rivals mixed the same way
S2 = {q: M.ours(q, c.five(q))["S2"] for q in QS}
R = {q: dict(c.R[q]) for q in QS}
for q in QS:
    L = M.fee(s.back(q, 1), c.five(q))
    for n in ("last +price", "last +days+price", "avg3 +price", "avg3 +days+price", "year_ago +price", "X1 else last", "X2 else last"):
        R[q][f"mix: half {n}, half last"] = (c.R[q][n] + L) / 2
frozen = [n for n in c.R[QS[0]] if not n.startswith("new")]
P2 = [q for q in QS if q <= "2016Q4"], [q for q in QS if "2017" <= q < "2020"], [q for q in QS if q > "2020"], [q for q in QS if q not in s.SEEN2]
for w in c.WAYS:
    print("S2, share", w)
    print("   744 named rivals     ", c.duel(S2, R, w, QS, names=frozen))
    print("   all rivals and mixes ", c.duel(S2, R, w, QS))
    for t, qs in zip(("2011 to 2016", "2017 to 2019", "2024 to 2026", "quarters not seen"), P2):
        print(f"     {t:18s}", c.duel(S2, R, w, qs))
    print("   main, all rivals and mixes", c.duel(c.O, R, w, QS))
