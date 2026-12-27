"""Builds data/revenue.csv, data/targets.csv, data/tariffs.csv from the saved Shenhua papers (studies/c_china_coal/data/txt).
The numbers were read by eye from the printed lines and typed in here only in data/typed.json (kept local, HKEX terms).
This script checks that every typed pair stands in its paper, and checks the electricity totals of the notices against the papers."""
import csv, hashlib, json, pathlib, re
H = pathlib.Path(__file__).resolve().parent; T = H.parent / "c_china_coal" / "data" / "txt"
P = {f.name.split("_")[1]: re.sub(r"[ \t]+", " ", f.read_text(encoding="utf8", errors="replace")) for f in T.glob("shenhua_*.txt")}
J = json.load(open(H / "data" / "typed.json", encoding="utf8"))
day = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
f_ = lambda x: f"{x:,}"
back = lambda q: f"{int(q[:4]) - 1}{q[4:]}"
def out(name, head, rows):
    with open(H / "data" / name, "w", newline="", encoding="utf8") as g: w = csv.writer(g); w.writerow(head); w.writerows(rows)
    print(name, len(rows), "rows, sha256", hashlib.sha256((H / "data" / name).read_bytes()).hexdigest())
R, far = [], []
for q, d, cur, comp in J["revenue"]:
    if comp and not re.search(rf"(?<![\d,]){f_(cur)}\s+(?:Decrease in power output dispatch and average power sales price\s+)?{f_(comp)}(?![\d,])", P[d]): far.append((q, d, f_(cur) in P[d], f_(comp) in P[d]))
    R.append([q, "first", cur, day(d), d])
    if comp: R.append([back(q), "comp", comp, day(d), d])
print(len(J["revenue"]), "papers; pairs not side by side in the text (read by eye):", far)
out("revenue.csv", ["ytd", "kind", "value", "printed", "paper"], R)
V = {r["month"]: r for r in csv.DictReader(open(H.parent / "c_china_coal" / "volumes.csv", encoding="utf8")) if r["company"] == "shenhua" and r["product"] == "power"}
def ytd(q):
    m, n = f"{q[:4]}-{int(q[-1]) * 3:02d}", f"{q[:4]}-{int(q[-1]) * 3 + 1:02d}"
    return float(V[m]["ytd_volume"]) if m in V else float(V[n]["ytd_volume"]) - float(V[n]["month_volume"])
ok, bad = 0, []
for q, d, cur, comp in J["revenue"]:
    if q < "2015Q4": continue
    v = f"{ytd(q):.2f}"
    if re.search(rf"(?<![\d.]){re.escape(v)}(?!\d)", P[d]): ok += 1
    else: bad.append((q, v))
print("electricity totals of the notices found again in the results paper:", ok, "| not found:", bad)
S = []
for y, d, target, last in J["targets"]:                      # in the paper's unit; turned into electricity sold with last year's own ratio
    sold = ytd(f"{y - 1}Q4"); a = [f_(x) if isinstance(x, int) else f"{x:,}" for x in (target, last)]
    if not all(x in P[d] for x in a): print("target not found", y, d, a)
    S.append([y, target / last * sold, sold, day(d)])
out("targets.csv", ["year", "target", "last_actual", "printed"], S)
A = []
for q, a, b in J["tariffs"]:
    d = next(x[1] for x in J["revenue"] if x[0] == q) if q != "2016Q1" else "20160429"
    if str(a) not in P[d] or str(b) not in P[d]: print("tariff not found", q, d, a, b)
    A.append([q, a, b, day(d)])
out("tariffs.csv", ["ytd", "tariff", "tariff_prior", "printed"], A)
