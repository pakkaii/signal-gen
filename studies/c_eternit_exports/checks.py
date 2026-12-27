"""Later checks, thought of after the first score. They prove nothing by themselves. Uses score_fixed.py's own functions."""
import contextlib, io, random, statistics as st
src = open("score_fixed.py", encoding="utf-8").read(); buf = io.StringIO(); G = {"__name__": "x"}
import sys
src = src.replace('sys.stdout.reconfigure(encoding="utf-8")', ""); 
with contextlib.redirect_stdout(buf): exec(src, G)
A, R, CNT, avg, miss, bar, back, fx, c, M, verdict = (G[k] for k in "A R CNT avg miss bar back fx c M verdict".split())
sys.stdout.reconfigure(encoding="utf-8")
def add(name, g):
    for q in CNT:
        b = [back(q, i) for i in range(0, 10)]
        try: A[q][name] = g(q, b)
        except KeyError: pass
d = lambda q: R[q] / fx(q)
print("## Rivals not named before the freeze")
add("X1_year_ago_x_growth_of_4q_sum", lambda q, b: R[b[4]] * sum(R[z] for z in b[1:5]) / sum(R[z] for z in b[5:9]))
add("X2_the_same_fx", lambda q, b: d(b[4]) * sum(d(z) for z in b[1:5]) / sum(d(z) for z in b[5:9]) * fx(q))
add("X3_year_ago_x_growth_of_last_2", lambda q, b: R[b[4]] * (R[b[1]] + R[b[2]]) / (R[b[5]] + R[b[6]]))
add("X4_the_same_fx", lambda q, b: d(b[4]) * (d(b[1]) + d(b[2])) / (d(b[5]) + d(b[6])) * fx(q))
add("X5_mean_last_2", lambda q, b: (R[b[1]] + R[b[2]]) / 2)
add("X6_mean_of_R04_fx_and_R02_fx", lambda q, b: (A[q]["R04_year_ago_x_growth_fx"] + A[q]["R02_year_ago_fx"]) / 2)
add("X7_mean_of_R04_fx_and_average_4", lambda q, b: (A[q]["R04_year_ago_x_growth_fx"] + A[q]["R06_average_4"]) / 2)
add("X8_mean_of_all_plain_R01_R02_R04", lambda q, b: (A[q]["R01_last_quarter"] + A[q]["R02_year_ago"] + A[q]["R04_year_ago_x_growth"]) / 3)
recent = [q for q in CNT if q > "2023"]
for k in [k for k in A[CNT[0]] | A[CNT[-1]] if k[0] == "X"]:
    S = [q for q in CNT if k in A[q]]; v = bar(S, k); w = bar(recent, k); print(f"  {k:36s} {v[0]}: {v[1]} of {v[2]}, last eight {v[3]}, ours {v[5]:.1f}% rival {v[6]:.1f}% | since 2024: {w[1]} of 11, {w[5]:.1f}% against {w[6]:.1f}%")
for q in CNT:
    for k in [k for k in A[q] if k[0] == "X"]: A[q].pop(k)
print("## The bar against EVERY named rival that has all quarters")
for k in G["riv"]:
    if len(G["has"](CNT, k)) == len(CNT):
        v = bar(CNT, k)
        if v[0] != "worth building": print(f"  only '{v[0]}' against {k}: {v[1]} of 27, last eight {v[3]}, {v[5]:.1f}% against {v[6]:.1f}%")
print("## Leaving out each quarter, those that change the bar's result:", {q: verdict([x for x in CNT if x != q]) for q in CNT if verdict([x for x in CNT if x != q]) != "worth building"})
print("## Without October 2016 to December 2017:", bar([q for q in CNT if not "2016Q4" <= q <= "2017Q4"], "R04_year_ago_x_growth"))
g = [(A[q]["OURS"] / R[q] - 1) * 100 for q in CNT]; print("## Signed miss: all", round(st.mean(g), 1), "since 2024", round(st.mean(g[16:]), 1), "too high in", sum(x > 0 for x in g[16:]), "of 11")
o = [(A[q]["OURS"] / R[q] - 1) * 100 for q in recent]; print("   miss followed by the opposite sign:", sum(a * b < 0 for a, b in zip(o, o[1:])), "of", len(o) - 1)
print("## Revenue per customs real by quarter")
rr = {q: R[q] / c(q, "brl") for q in CNT}; print("  2015-18: lowest %.2f mean %.2f highest %.2f; since 2024: %.2f %.2f %.2f" % (min(list(rr.values())[:16]), st.mean(list(rr.values())[:16]), max(list(rr.values())[:16]), min(list(rr.values())[16:]), st.mean(list(rr.values())[16:]), max(list(rr.values())[16:])))
print("## Half-years added up (our quarterly forecasts summed against revenue):", [(q[:4] + ("H1" if q[5] == "2" else "H2"), round(((A[q]["OURS"] + A[back(q, 1)]["OURS"]) / (R[q] + R[back(q, 1)]) - 1) * 100, 1)) for q in CNT if q[5] in "24"])
print("## Noise added to each customs month (200 tries): how often the bar is still met")
random.seed(7); keep = {m: dict(r) for m, r in M.items()}
for s in (.03, .05, .10):
    n = 0; w = []
    for _ in range(200):
        for m in M: M[m]["fob_usd"] = float(keep[m]["fob_usd"] or 0) * (1 + random.gauss(0, s))
        for q in CNT: A[q]["OURS"] = G["fc"](q)["OURS"]
        v = verdict(CNT); n += v == "worth building"; w.append(avg(CNT, "OURS"))
    print(f"  {s:.0%} noise: met in {n / 2:.0f}% of tries, average miss {st.mean(w):.1f}%")
for m in M: M[m].update(keep[m])
f4 = ["2025Q4", "2026Q1", "2026Q2", "2026Q3"]; b = sum(c(q, "brl") for q in f4)
print("## Next: ratio for October to December 2026 =", round(sum(R[q] for q in f4) / b, 4), "| last four quarters: revenue", round(sum(R[q] for q in f4), 1), "customs reais", round(b, 1))
