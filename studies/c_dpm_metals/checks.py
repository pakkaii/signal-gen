"""Checks made AFTER the first score (nothing here changes the verdict line of score.py). Run: python -X utf8 checks.py > checks.txt"""
import statistics as st, itertools
import score as S
ALL = S.cases(); C = [r for r in ALL if S.out23(r["q"]) and r["q"] not in S.LEFT_OUT]
avg = st.mean(r["a"] for r in C); last8 = {r["q"] for r in C[-8:]}
def score(cs, f, own=lambda r: r["ours"]):
    out = []
    for me in (0, 1):
        d = [r["a"] if me == 0 else st.mean(x["a"] for x in cs) for r in cs]; L8 = {r["q"] for r in cs[-8:]}
        o = [abs(own(r) - r["a"]) / k for r, k in zip(cs, d)]; s = [abs(f(r) - r["a"]) / k for r, k in zip(cs, d)]
        w = [x < y for x, y in zip(o, s)]; w8 = sum(x for x, r in zip(w, cs) if r["q"] in L8)
        g = S.grade(sum(w), len(w), w8, st.mean(o), st.mean(s))
        if g == 'worth building' and S.grade(sum(w) - 1, len(w), w8 - 1, st.mean(o), st.mean(s)) != g: g = 'caution'   # RULES.md: held at caution if one more lost quarter would undo it
        out.append((sum(w), w8, st.mean(o), st.mean(s), g))
    return out
def show(nm, res): print(f"{nm:88s}", " | ".join(f"won {w:2d}, last8 {e}, {o:.2%} / {s:.2%} {g}" for w, e, o, s, g in res))
print("1. The rivals nearest to the hardest one (miss as % of the quarter | as % of the average quarter)")
nm = sorted(C[0]["simple"], key=lambda n: st.mean(abs(r["simple"][n] - r["a"]) / r["a"] for r in C))[:10]
for n in nm: show(n, score(C, lambda r: r["simple"][n]))
n64 = [min((score(C, lambda r: r["simple"][n])[i][4] for i in (0, 1)), key=S.RANK.get) for n in C[0]["simple"]]
print("grade against each of the", len(n64), "simple forecasts on its own (lower of two):", {g: n64.count(g) for g in set(n64)})
print("\n2. Independent calculation of our formula")
import csv, pathlib
R = lambda f: list(csv.DictReader(open(pathlib.Path("data") / f, encoding="utf8")))
P = {(r["metal"], r["quarter"]): float(r["average"]) for r in R("prices.csv")}
val, rev = {}, {}
for r in R("units.csv"):
    if r["booked"] == "y": k = (r["quarter"], r["mine"] == "Vares"); val[k] = val.get(k, 0) + float(r["sold"]) * P[(r["metal"], r["quarter"])] * (.001 if r["metal"] in ("gold", "silver") else 1)
for r in R("revenue.csv"): k = (r["quarter"], r["mine"] == "Vares"); rev[k] = rev.get(k, 0) + float(r["revenue"])
Q = sorted({k[0] for k in rev}); bad = 0; ratios = {}
for r in ALL:
    q = S.qs(r["q"]); b = Q[Q.index(q) - 4:Q.index(q)]; ks = (False, True) if q >= "2026Q1" else (False,)
    s = lambda d, x: sum(d.get((x, k), 0) for k in ks)
    f = s(val, q) * sum(s(rev, x) for x in b) / sum(s(val, x) for x in b); ratios[q] = s(rev, q) / s(val, q)
    bad += abs(f - r["ours"]) > 1e-6
print(len(ALL), "forecasts, different:", bad)
v = [ratios[S.qs(r["q"])] for r in C]
ch = [abs(ratios[b] / ratios[a] - 1) for a, b in zip(sorted(ratios), sorted(ratios)[1:])]
print(f"revenue / value of metal sold: 2017 to 2019 {st.mean(v[:11]):.0%} on average, 2024 on {st.mean(v[11:]):.0%}; middle change from one quarter to the next {st.median(ch):.1%}, largest {max(ch):.1%}")
print("\n3. Harder rivals thought of after the score: last quarter's ratio instead of the 4-quarter one, three-way mixes, other weights")
extra = {}
for r in C:
    q = r["q"]; S.scope(q >= S.VARES_FROM); L = r["L"]; V = lambda k: S.value(S.booked(k), k)
    r1 = S.rev[L] / V(L); r4 = sum(S.rev[L - i] for i in range(4)) / sum(V(L - i) for i in range(4)); r2 = (S.rev[L] + S.rev[L - 1]) / (V(L) + V(L - 1))
    M = lambda m: st.mean(S.value(S.booked(L - i), q) for i in range(m)); g = r["plan"]["middle, even split"]; s = r["simple"]
    x = extra[q] = {}
    x["plan, last quarter's ratio"] = g / r4 * r1; x["plan, 2-quarter ratio"] = g / r4 * r2
    for m in (3, 4, 6, 8):
        x[f"average metal of last {m} x prices x last quarter's ratio"] = M(m) * r1
        x[f"half plan, half average metal of last {m}, last quarter's ratio"] = (g / r4 + M(m)) / 2 * r1
        x[f"half plan, half average metal of last {m}, 4-quarter ratio"] = (g / r4 + M(m)) / 2 * r4
        a = s[f"average of last {m} x metal prices"]
        x[f"two thirds plan, one third average of last {m}"] = (2 * g + a) / 3; x[f"one third plan, two thirds average of last {m}"] = (g + 2 * a) / 3
        x[f"a third each: plan, average of last {m}, year ago x prices"] = (g + a + s["year ago x metal prices"]) / 3
    x["half of each plan split, even and last year's"] = (g + r["plan"]["middle, last year's split"]) / 2
    x["plan between middle and low end"] = (g + r["plan"]["low, even split"]) / 2
    x["half of that, half average of last 6"] = (x["plan between middle and low end"] + s["average of last 6 x metal prices"]) / 2
res = {n: score(C, lambda r: extra[r["q"]][n]) for n in extra[C[0]["q"]]}
for n in sorted(res, key=lambda n: res[n][0][3])[:12]: show(n, res[n])
g = [min((a[4] for a in v), key=S.RANK.get) for v in res.values()]; print(len(res), "tried; grades:", {k: g.count(k) for k in set(g)}, "; hardest as % of the average quarter:", min((v[1][3], n) for n, v in res.items()))
print("\n4. Simplest version that works: metal sold x prices x last quarter's ratio, against the first-score rivals")
for n in nm[:2] + ["half plan (even split), half average of last 8 x metal prices"]: show(n, score(C, lambda r: r["simple"][n], own=lambda r: r["short"]["metal sold x prices x last quarter's ratio"]))
for n in sorted(res, key=lambda n: res[n][0][3])[:3]: show(n, score(C, lambda r: extra[r["q"]][n], own=lambda r: r["short"]["metal sold x prices x last quarter's ratio"]))
seen = {S.qi(x) for x in ("2017Q1", "2017Q3", "2024Q3", "2024Q4", "2026Q3")}; un = [r for r in C if r["q"] not in seen]
print("our formula, 17 quarters not partly seen:"); [show(n, score(un, lambda r: r["simple"][n])) for n in nm[:2] + [nm[3], nm[4]]]
print("\n5. By quarter: does the notice help most when sales are far from the plan? (miss of ours / of the hardest)")
h = nm[0]; big = sorted(C, key=lambda r: -abs(r["simple"][h] / r["a"] - 1))[:8]
print("the 8 quarters the rival missed most: ours", f"{st.mean(abs(r['ours'] / r['a'] - 1) for r in big):.1%}", "rival", f"{st.mean(abs(r['simple'][h] / r['a'] - 1) for r in big):.1%}", [S.qs(r["q"]) for r in big]); rest = [r for r in C if r not in big]
print("the other 14: ours", f"{st.mean(abs(r['ours'] / r['a'] - 1) for r in rest):.1%}", "rival", f"{st.mean(abs(r['simple'][h] / r['a'] - 1) for r in rest):.1%}")
S.scope(True); L = S.qi("2026Q3"); print("\n6. Next, 2026Q4: ratio of last four quarters", round(sum(S.rev[L - i] for i in range(4)) / sum(S.value(S.booked(L - i), L - i) for i in range(4)), 2), "; of last quarter", round(S.rev[L] / S.value(S.booked(L), L), 2))
import openpyxl
wb = openpyxl.load_workbook("../c_antofagasta/data/CMO-Historical-Data-Monthly.xlsx", read_only=True)
q = S.qi("2026Q4"); m = [r for r in wb["Monthly Prices"].iter_rows(values_only=True) if r[0] in ("2026M10", "2026M11")]
for me, c in {"copper": 64, "lead": 65, "zinc": 68, "gold": 69, "silver": 71}.items(): S.price[(me, q)] = st.mean(float(r[c]) for r in m) / (1 if me in ("gold", "silver") else 2204.62262)
S.scope(True); f = S.forecasts(q, S.D("2027-01-10"), S.booked(L))
print("\n7. 2026Q4 with October and November prices only:", {k: round(S.price[(k, q)], 2) for k in S.SCALE}, "\n   rivals (million dollars):", {n: round(v) for n, v in f["simple"].items() if n in nm[:2] + [nm[3], nm[4], "average of last 6 x metal prices"]}, "\n   plan alone:", {k: round(v) for k, v in f["plan"].items() if "even" in k})
