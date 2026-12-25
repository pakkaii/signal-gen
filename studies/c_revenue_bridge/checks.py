"""Later looks at the first score. Nothing here changes a forecast; every line is an extra, not a frozen test."""
import csv
import random
import statistics as st
import sys
import score as s
from build_inputs import table
from cal import back

sys.stdout.reconfigure(encoding="utf-8")
R = [r for g in s.FIRMS for q in s.QS for r in [s.forecast(g, q)[0]] if r]
KEY = {(r["g"], r["q"]): r for r in R}


def pool(X, k):
    gs = sorted({r["g"] for r in X})
    return st.mean(st.mean(r["miss"][k] for r in X if r["g"] == g) for g in gs)


def line(name, X, a="MAIN", b="R3_constant_fx"):
    p, q = pool(X, a), pool(X, b)
    w = sum(r["miss"][a] < r["miss"][b] for r in X)
    print(f"  {name:<46} {p:5.2f} against {q:5.2f} ({100 * (p / q - 1):+5.1f}%), won {w} of {len(X)}")


print("1. Main against R3, leaving things out")
line("all", R)
for g in s.FIRMS:
    line("without " + g, [r for r in R if r["g"] != g])
res = [(100 * (pool(X, "MAIN") / pool(X, "R3_constant_fx") - 1), q) for q in s.QS for X in [[r for r in R if r["q"] != q]]]
print("  one calendar quarter left out: from", "%+.1f%% (without %s)" % min(res), "to", "%+.1f%% (without %s)" % max(res),
      "; still 10% or more smaller in", sum(a <= -10 for a, _ in res), "of", len(res))
random.seed(1)
B = []
for _ in range(4000):
    qs = random.choices(s.QS, k=len(s.QS))
    X = [r for q in qs for r in R if r["q"] == q]
    B.append(100 * (pool(X, "MAIN") / pool(X, "R3_constant_fx") - 1))
B.sort()
print(f"  calendar quarters redrawn 4000 times: middle {B[2000]:+.1f}%, 90% range {B[200]:+.1f}% to {B[3800]:+.1f}%, main not better in {100 * sum(b >= 0 for b in B) / 4000:.0f}%, "
      f"less than 10% better in {100 * sum(b > -10 for b in B) / 4000:.0f}%")
line("quarters without an Easter move (days within 1%)", [r for r in R if abs(r["dn"]) <= 1])
line("quarters with days off by more than 1%", [r for r in R if abs(r["dn"]) > 1])
line("currency moved sales by more than 4%", [r for r in R if abs(r["fx"]) > 4])
line("currency moved sales by 4% or less", [r for r in R if abs(r["fx"]) <= 4])
line("three distributors only", [r for r in R if r["g"] in ("Indutrade", "Addtech", "Lagercrantz")])
line("the other three", [r for r in R if r["g"] in ("Randstad", "Securitas", "Loomis")])

print("\n2. What each part brings (pool average miss)")
line("purchases by name (no days) against R3", R, "S1_no_days", "R3_constant_fx")
line("working days on top of that", R, "MAIN", "S1_no_days")
line("purchases by name against none", R, "MAIN", "S2_no_purchases")
line("currency only: year ago x currency against year ago", R, "FX_only", "SAME_YEAR")
line("currency on top of organic growth (R2)", R, "R2_organic_fx", "ORG_no_fx")
for r in R:
    f = 1 + r["fx"] / 100
    p1 = r["out"]["MAIN"] - r["out"]["S2_no_purchases"]
    r["out"]["MAIN_no_fx"] = r["out"]["S2_no_purchases"] / f + p1
    l = KEY.get((r["g"], back(r["q"])))
    L = s.fig[r["g"], back(r["q"])]
    r["out"]["R3_days"] = r["out"]["R3_constant_fx"] * (r["out"]["S2_no_purchases"] / (r["out"]["R2_organic_fx"]))
    for k in ("MAIN_no_fx", "R3_days"):
        r["miss"][k] = abs(r["out"][k] / r["act"] - 1) * 100
line("currency inside the main formula", R, "MAIN", "MAIN_no_fx")
line("main against R3 with the same day correction", R, "MAIN", "R3_days")
l8 = [r for r in R if r["q"] in s.LAST8]
line("the same, last 8 quarters", l8, "MAIN", "R3_days")

print("\n3. Our currency and purchase estimates against the effects later printed (points of year-ago sales)")
for g in ("Securitas", "Loomis"):
    raw = {}
    for x in s.rows("figures.csv"):
        if x["group"] == g and x["organic_pct"]:
            raw[x["quarter"]] = (float(x["organic_pct"]), float(x["purchase_pct"] or 0), float(x["revenue"]))
    fx, pu = [], []
    for r in R:
        if r["g"] == g and r["q"] in raw:
            o, p, rev = raw[r["q"]]
            tot = 100 * (rev / s.fig[g, back(r["q"], 4)]["rev"] - 1)
            fx.append((r["fx"] - (tot - o - p), r["q"]))
            pu.append((r["p"] - p, r["q"]))
    for n, v in (("currency", fx), ("purchases", pu)):
        print(f"  {g:<11}{n:<10} average error {st.mean(a for a, _ in v):+.2f}, average size of error {st.mean(abs(a) for a, _ in v):.2f}, worst " + ", ".join(f"{q} {a:+.1f}" for a, q in sorted(v, key=lambda t: -abs(t[0]))[:4]))
for g in ("Indutrade", "Lagercrantz", "Addtech"):
    v = [(r["p"] - s.fig[g, r["q"]]["pur"], r["q"]) for r in R if r["g"] == g and s.fig[g, r["q"]]["pur"] is not None]
    print(f"  {g:<11}purchases  average error {st.mean(a for a, _ in v):+.2f}, average size of error {st.mean(abs(a) for a, _ in v):.2f}, worst " + ", ".join(f"{q} {a:+.1f}" for a, q in sorted(v, key=lambda t: -abs(t[0]))[:4]))

print("\n4. The part nobody can compute: change in organic growth from one quarter to the next (points, average size)")
for g in s.FIRMS:
    v = [abs(s.fig[g, q]["org"] - s.fig[g, back(q)]["org"]) for q in s.QS if s.fig.get((g, back(q)), {}).get("org") is not None and s.fig[g, q]["org"] is not None]
    m = st.mean(r["miss"]["MAIN"] for r in R if r["g"] == g)
    b = st.mean(100 * (r["out"]["MAIN"] / r["act"] - 1) for r in R if r["g"] == g)
    print(f"  {g:<11} {st.mean(v):.1f}   our miss {m:.2f}, our average lean {b:+.2f}")

print("\n5. Lead in days by group (shortest, middle, longest)")
for g in s.FIRMS:
    v = sorted(r["lead"] for r in R if r["g"] == g)
    print(f"  {g:<11} {v[0]} {v[len(v) // 2]} {v[-1]}")

print("\n6. Another simple forecast, added afterwards: R3 with the average of the last four quarters' growth and purchases")
X = []
for r in R:
    q4 = [s.fig.get((r["g"], back(r["q"], k)), {}) for k in (1, 2, 3, 4)]
    if all(x.get("org") is not None and x.get("pur") is not None for x in q4):
        a = st.mean(x["org"] + x["pur"] for x in q4) / 100
        r["miss"]["R4_four"] = abs(r["out"]["SAME_YEAR"] * (1 + a) * (1 + r["fx"] / 100) / r["act"] - 1) * 100
        X.append(r)
line("main against it (quarters with four in hand)", X, "MAIN", "R4_four")
line("main against R3, same quarters", X)
