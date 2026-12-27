"""After the score: the main formula worked out again by separate code, lost quarters, one flipped win, and the next live forecast."""
import csv, datetime as dt, statistics as st
D = dt.date.fromisoformat; qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1; qs = lambda q: f"{q // 4}Q{q % 4 + 1}"
C, R = {}, {}
for r in csv.DictReader(open("data/counts.csv", encoding="utf8")): C.setdefault((r["company"], qi(r["quarter"])), []).append((r["printed"], int(r["flats"]), r["kind"]))
for r in csv.DictReader(open("data/revenue.csv")): R[r["company"], qi(r["quarter"])] = (float(r["revenue"]), r["results_date"])
f = {(r["company"], qi(r["quarter"])): r for r in csv.DictReader(open("data/forecasts.csv", encoding="utf8"))}
bad = 0
for (c, q), r in f.items():
    n = sorted(x for x in C[c, q] if x[2] == "notice" and (D(R[c, q][1]) - D(x[0])).days >= 5)[-1]
    done = [k for k in range(q - 1, q - 8, -1) if (c, k) in R and R[c, k][1] < n[0]][:4]
    fl = [sorted(x for x in C[c, k] if x[0] <= n[0])[-1][1] for k in done]
    bad += abs(n[1] * sum(R[c, k][0] for k in done) / sum(fl) - float(r["ours"])) > .02
print(len(f), "forecasts worked out again by separate code;", bad, "differ")
H = {"lokum": "target (last year's split), else average of last 4", "atal": "average of last 3", "develia": "target (even split), else average of last 4"}
TARGET_LEFT = {"atal": 865, "develia": 444}                       # company's 2026 target less flats of nine months
for c, h in H.items():
    w = [(q, float(r["ours"]) / float(r["actual"]) - 1, abs(float(r["ours"]) - float(r["actual"])) < abs(float(r[h]) - float(r["actual"]))) for (cc, q), r in sorted(f.items()) if cc == c and r["counted"] == "True"]
    n, k, k8 = len(w), sum(x[2] for x in w), sum(x[2] for x in w[-8:])
    print(f"{c}: won {k} of {n}, last 8 {k8}; lost {[qs(x[0]) for x in w if not x[2]]}; average signed miss {st.mean(x[1] for x in w):+.1%}, since 2024 {st.mean(x[1] for x in w if x[0] >= 8096):+.1%}")
    print(f"   one more loss: {k - 1} of {n} = {(k - 1) / n:.0%}, last 8 at worst {k8 - 1} ->", "still worth building" if (k - 1) / n >= .7 and k8 - 1 >= 5 else "no longer worth building")
    if c == "atal": v = [x for x in w if qs(x[0]) != "2017Q2"]; print("   without 2017Q2, whose base needed an estimated split:", sum(x[2] for x in v), "of", len(v))
    last = [k for (cc, k) in R if cc == c and k >= qi("2025Q4")]
    pf = sum(R[c, k][0] for k in last) / sum(sorted(C[c, k])[-1][1] for k in last)
    print(f"   October to December 2026: {pf:.4f} million zloty per flat; average of last 4 {sum(R[c, k][0] for k in last) / 4:.1f}, last 3 {sum(R[c, k][0] for k in sorted(last)[-3:]) / 3:.1f}" + (f"; by the company's target {TARGET_LEFT[c]} flats left = {TARGET_LEFT[c] * pf:.0f}" if c in TARGET_LEFT else ""))
