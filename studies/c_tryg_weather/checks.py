"""Checks after the score. They do not change the verdict."""
import numpy as np
from score import *
cl, pm, ix, nm, nt, fac = load(); rows = table(cl, pm, ix, nm, nt); c = [r for r in rows if COUNT(r["p"])]
H1 = "half_sameall_avg3"
def line(t, rs, h=None, get=lambda r: r["main"]):
    g = grade(rs, show=False, get=get); k = h or g["h"]
    if k == "two_hardest": k = H1
    a = [abs(get(r) - r["y"]) for r in rs]; b = [abs(r["A"][k] - r["y"]) for r in rs]
    print(f"{t}: n={len(rs)} ours {np.mean(a):.2f}; against {g['h']} {g['r']:.2f}, won {g['w']}; against the fixed rival {k} {np.mean(b):.2f}, won {sum(x < y - 1e-12 for x, y in zip(a, b))}")
line("all counted", c, H1)
line("2016 to 2019", [r for r in c if r["p"] < "2020"], H1)
line("2024 to 2026 (last three years)", [r for r in c if r["p"] > "2023"], H1)
big = max(c, key=lambda r: r["S"])["p"]; line(f"without the biggest storm quarter ({big})", [r for r in c if r["p"] != big], H1)
line("without 2024Q3 (partly seen before)", [r for r in c if r["p"] != "2024Q3"], H1)
line("without Alka's first four quarters", [r for r in c if not "2018Q4" <= r["p"] <= "2019Q3"], H1)
o = sorted(c, key=lambda r: r["S"]); line("9 quarters with the least storm", o[:9], H1); line("9 with the most", o[-9:], H1)
for n, q in (("January to March and October to December", "14"), ("April to September", "23")): line(n, [r for r in c if r["p"][5] in q], H1)
v = [grade([x for x in c if x is not r], show=False) for r in c]; print("each quarter removed once:", {k: sum(x["v"] == k for x in v) for k in {x["v"] for x in v}}, "smallest and largest gain", round(min(1 - x["m"] / x["r"] for x in v), 2), round(max(1 - x["m"] / x["r"] for x in v), 2))
s = [(r["main"] - r["A"]["avg8"]) * (r["y"] - r["A"]["avg8"]) > 0 for r in c]; print("right side of the last 8:", sum(s), "of", len(s))
s = [(r["A"]["sameall"] - r["A"]["avg8"]) * (r["y"] - r["A"]["avg8"]) > 0 for r in c]; print("same, by the plain same-quarter average:", sum(s), "of", len(s))
for k in ("S", "R"):
    print(k, "correlation with the figure, 51 quarters", round(np.corrcoef([ix[p][k] for p in cl], [cl[p] for p in cl])[0, 1], 2),
          "| after taking out each calendar quarter's average", round(np.corrcoef(*[[x[p] - np.mean([x[q] for q in cl if q[5] == p[5]]) for p in cl] for x in ({q: ix[q][k] for q in cl}, cl)])[0, 1], 2))
# thought of after the score, one version, for information: same-quarter average plus the storm term measured from its own same-quarter average
ps = sorted(cl, key=num)
for r in c:
    past = ps[:ps.index(r["p"])]; same = [q for q in past if q[5] == r["p"][5]]; b = slopes(cl, ix, past, ["S", "R"])[1]
    r["season_plus"] = max(0, r["A"]["sameall"] + sum(w * (ix[r["p"]][k] - np.mean([ix[q][k] for q in same])) for k, w in b.items()))
line("AFTERTHOUGHT season + weather", c, H1, lambda r: r["season_plus"])
g = grade(c, get=lambda r: r["season_plus"], show=False); print("   verdict words in points", g["v"], "last 8:", g["w8"])
for n, e in (("plain fit", "plain_fit"), ("storm only", "storm_only")):
    for own in (0, 1.0): g = grade(c, own=own, get=lambda r: r["B"][e], show=False); print(f"{n} against the rivals, measure {own}: won {g['w']} of {g['n']}, last 8 {g['w8']}, {g['m']:.2f} against {g['r']:.2f} ({g['h']})")
w = np.mean([ix[p]["S0"] for p in ix]) ; print("mean S, all years", round(w, 2))
