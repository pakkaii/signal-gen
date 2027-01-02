"""Made AFTER the first score; changes no verdict. Where the misses come from, and rivals not in the frozen list."""
import statistics as st, sys, score as s
allq = [q for q in sorted(s.LINES) if q >= "2014Q3" and s.sh(q, -4) in s.LINES]; cnt = [q for q in allq if not "2020" <= q[:4] < "2024"]
K = ("t_league", "t_euro", "tv_lfp", "tv_uefa"); m = {k: [] for k in K + ("rest",)}; y = {k: [] for k in K + ("rest",)}
print("miss of each part, forecast less reported, EUR m\nquarter " + " ".join(f"{k:>9}" for k in m))
for q in cnt:
    a, b, d = s.LINES[q], s.LINES[s.sh(q, -4)], s.parts(q)
    e = [b[k] + x - a[k] for k, x in zip(K, d)]; yy = [b[k] - a[k] for k in K]
    r = (b["total"] - sum(b[k] for k in K)) - (a["total"] - sum(a[k] for k in K))
    print(q, " " + " ".join(f"{x:9.1f}" for x in e + [r]))
    for k, x, z in zip(m, e + [r], yy + [r]): m[k].append(abs(x)); y[k].append(abs(z))
print("average", " ".join(f"{st.mean(m[k]):8.1f}" for k in m)); print("yr ago ", " ".join(f"{st.mean(y[k]):8.1f}" for k in m))
miss = lambda f: 100 * st.mean(abs(f(q) - s.LINES[q]["total"]) / s.LINES[q]["total"] for q in cnt)
R = lambda q: s.forecasts(q)[1]
for n, f in {"half F3, half YAG": lambda q: (R(q)["F3"] + R(q)["YAG"]) / 2, "F3, last quarter, year ago, thirds": lambda q: (R(q)["F3"] + R(q)["L1"] + R(q)["YA"]) / 3, "half F3, half average of two": lambda q: (R(q)["F3"] + R(q)["A2"]) / 2, "half MAIN, half last quarter": lambda q: (s.forecasts(q)[0]["MAIN"] + R(q)["L1"]) / 2, "frozen hardest": lambda q: R(q)["H_F3_L1"]}.items(): print(f"{n}: {miss(f):.1f}%")
g = lambda q: abs((s.forecasts(q)[0]["MAIN"] + R(q)["L1"]) / 2 - s.LINES[q]["total"]) < abs(R(q)["H_F3_L1"] - s.LINES[q]["total"]) - 1e-9
print("half MAIN half last quarter beats half F3 half last quarter in", sum(map(g, cnt)), "of", len(cnt))
