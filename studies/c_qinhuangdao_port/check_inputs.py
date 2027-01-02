"""Checks of the input tables, no amounts printed; writes inputs.sha256."""
import csv, hashlib, pathlib, re, read_docs as r
H = pathlib.Path(__file__).resolve().parent; rd = lambda n: {(int(x["year"]), int(x["quarter"])): x for x in csv.DictReader(open(H / "data" / n))}
R, T, P = rd("revenue.csv"), rd("tonnes.csv"), rd("ports.csv"); ok = bad = none = 0
for (y, q), x in R.items():                       # the table against the sentence or the summary table
    s = r.text(H / f"data/docs/report_{y}Q{q}.pdf"); v = float(x["ytd"])
    c = [float(a.replace(",", "")) * {"million": 1e6, "thousand": 1e3, "billion": 1e9}[u] for a, u in re.findall(r"RMB\s?([\d,]+(?:\.\d+)?)\s+(million|thousand|billion)", s)]
    z = [r.num(a) for a in re.findall(r"^\s*Revenue\s+(\d[\d,]{6,}\.\d\d)", s, re.M)] + [r.num(a) for l in re.findall(r"^\s*(?:Operating r|R)evenue\s+\d.*$", s, re.M) for a in re.findall(r"\d[\d,]{6,}\.\d\d", l)]
    hit = any(abs(a / v - 1) < 1e-4 for a in c) or sum(abs(a - v) < 1 for a in z) >= 1
    ok += hit; bad += not hit
    if not hit: print("revenue not found again in words", y, q)
print("revenue found again elsewhere in the same paper:", ok, "of", ok + bad)
K = "coal ore oil container general total".split(); low = 0
for (y, q), x in T.items():
    if q > 1 and (y, q - 1) in T: low += any(float(x[k]) <= float(T[y, q - 1][k]) for k in K)
print("year to date of tonnes that fails to rise:", low)
print("rows:", len(R), "papers,", len(T), "notices; tonnes by cargo equal tonnes by port:", sum(abs(float(T[k]["total"]) - sum(float(P[k][c]) for c in ("Qinhuangdao", "Caofeidian", "Huanghua"))) < .05 for k in T))
with open(H / "inputs.sha256", "w") as f:
    for n in ("revenue", "tonnes", "ports", "fees", "regions", "early", "scope"): f.write(hashlib.sha256((H / f"data/{n}.csv").read_bytes()).hexdigest() + f"  data/{n}.csv\n")
