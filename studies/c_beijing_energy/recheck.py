"""Second, separate rebuild from the local tables (does not import score.py). Prints percentages only.
Rebuilt: our forecast from 2016H2 on (output per province printed in the papers) and the hardest rival, last half-year x growth in average capacity."""
import csv, pathlib, collections
D = pathlib.Path(__file__).resolve().parent / "data"
R = lambda f: list(csv.DictReader(open(D / f, encoding="utf8")))
rev, fx = {}, {r["half"]: float(r["cny_per_hkd"]) for r in R("fx.csv")}
y = {r["report"]: float(r["ytd"]) for r in R("revenue.csv")}
for k in sorted(y):
    v = y[k] - (y[k[:4] + "H1"] if k[-1] == "2" else 0)
    rev[k] = v * fx[k] if k < "2015" else v
prev = lambda k: k[:4] + "H1" if k[-1] == "2" else f"{int(k[:4]) - 1}H2"
out = collections.defaultdict(lambda: collections.defaultdict(float)); cap = collections.defaultdict(float)
for r in R("notices.csv"):
    if r["name"].endswith("c") or r["held"] == "other": continue
    if r["period"][-1] in "24": out[r["period"][:4] + ("H1" if r["period"][-1] == "2" else "H2")][r["province"]] += float(r["ytd"])
    cap[r["period"]] += float(r["capacity"] or 0)
half = {k: {p: d.get(p, 0) - (out[k[:4] + "H1"].get(p, 0) if k[-1] == "2" else 0) for p in set(d) | (set(out[k[:4] + "H1"]) if k[-1] == "2" else set())} for k, d in list(out.items())}
tar = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0]))
for r in R("tariffs.csv"):
    if r["mwh"]:
        t = tar[r["report"]][r["province"]]; t[0] += float(r["mwh"]); t[1] += float(r["revenue"])
mc = lambda k: (cap[k[:4] + ("Q1" if k[-1] == "1" else "Q3")] + cap[k[:4] + ("Q2" if k[-1] == "1" else "Q4")]) / 2
print("last half-year x growth in average capacity, British plants and the December 2025 step left alone:", {k: f"{rev[prev(k)] * mc(k) / mc(prev(k)) / rev[k] - 1:+.1%}" for k in sorted(rev) if k > "2017H1"})
print("half  ours%  output%chg  revenue-per-MWh%chg on last half-year | on a year ago | quoted from tables only")
for k in sorted(rev):
    if k < "2016H2" or prev(k) not in tar: continue
    T, m = tar[prev(k)], half[k]; a, b = sum(v[0] for v in T.values()), sum(v[1] for v in T.values())
    f = sum(v * (T[p][1] / T[p][0] if p in T and T[p][0] else b / a) for p, v in m.items())
    M = lambda q: sum(half[q].values()); u = lambda q: rev[q] / M(q); ya = f"{int(k[:4]) - 1}{k[4:]}"
    print(k, f"{f / rev[k] - 1:+7.1%} {M(k) / M(prev(k)) - 1:+7.1%} {u(k) / u(prev(k)) - 1:+7.1%} | {u(k) / u(ya) - 1:+7.1%}" if ya in half and M(ya) else f"{f / rev[k] - 1:+7.1%}")
