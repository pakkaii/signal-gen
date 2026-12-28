"""Turns the figures typed in from the reports (data/raw_*, kept local) into the files score.py reads. No figure of the arm here."""
import csv, datetime as dt, pathlib, re, sys
import fx
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
f = lambda x: float(x) if x not in ("", "NA", None) else None
code = lambda per: f"{int(per[3:]) - 1}-09" if per[:2] == "H1" else f"{per[3:]}-03"          # H1 2016 = April to September 2015
sub = lambda a, b: a - b if None not in (a, b) else None
def write(p, head, rows):
    with open(p, "w", newline="", encoding="utf8") as fh: w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows([["" if x is None else x for x in r] for r in rows])
g = {r["period"]: r for r in csv.DictReader(open(D / "raw_group.csv", encoding="utf8"))}
out, one = [], []
for per, r in g.items():
    y = per[3:]; h1 = g["H1 " + y]
    v = [f(r[k]) for k in ("owners", "total", "revenue")]; o = None if r["ogl"] == "NA" else f(r["ogl"]) + (f(r["sbp"]) or 0)
    if per[:2] == "FY":
        v = [sub(a, f(h1[k])) for a, k in zip(v, ("owners", "total", "revenue"))]
        o = None if h1["ogl"] == "NA" or o is None else o - f(h1["ogl"]) - (f(h1["sbp"]) or 0)
    out.append([code(per)] + [round(x / 1000, 3) for x in v] + [r["printed"]]); one.append([code(per), None if o is None else round(o / 1000, 3)])
write(H / "reported.csv", ["half", "owners_profit", "total_profit", "revenue", "printed"], out)
write(H / "reported_profit.csv", ["half", "owners_profit_hkd_million", "printed"], [[r[0], r[1], r[4]] for r in out])
write(D / "oneoffs.csv", ["half", "oneoffs"], one)
P = []
for line in open(D / "raw_peers.txt", encoding="utf8"):
    nm, cur, body = line.strip().split("|"); v, d = {}, {}
    for m in re.finditer(r"(H1 |FY)(\d\d) ([\d.]+)(?: \(([\d-]+)\))?", body): v[m[1].strip(), 2000 + int(m[2])] = float(m[3]); d[m[1].strip(), 2000 + int(m[2])] = m[4]
    def val(k, y):                                                  # in yuan for Kunlun: it changed its reporting money in 2017
        x = v.get(("H1", y)) if k == "H1" else sub(v.get(("FY", y)), v.get(("H1", y)))
        if x is not None and cur == "MIX" and y <= 2016: x /= fx.avg(dt.date(y, 1, 1), dt.date(y, 6, 30)) if k == "H1" else fx.avg(dt.date(y, 7, 1), dt.date(y, 12, 31))
        return x
    for y in range(2014, 2027):
        for k in ("H1", "FY"):
            a, b = val(k, y), val(k, y - 1); pd = d.get((k, y))
            if pd: P.append([nm, f"{y}-09" if k == "H1" else f"{y + 1}-03", round(a / b, 4) if a is not None and b is not None and a > 0 and b > 0 else None, pd])
write(D / "peers.csv", ["peer", "half", "growth", "printed"], P)
q = {r["period"]: (f(r["volume"]), f(r["growth"])) for r in csv.DictReader(open(D / "raw_volumes.csv", encoding="utf8"))}
full = lambda y: q[f"FY {y}"][0] or q[f"FY {y + 1}"][0] / q[f"FY {y + 1}"][1]                   # years not read: next year / its printed growth
V = []
for y in range(2015, 2028):
    h = q[f"H1 {y}"][0]; V.append([f"{y - 1}-09", round(h / q[f"H1 {y - 1}"][0], 4), None, g[f"H1 {y}"]["printed"]])
    if y < 2027: V.append([f"{y}-03", round((full(y) - h) / (full(y - 1) - q[f"H1 {y - 1}"][0]), 4), None, g[f"FY {y}"]["printed"]])
write(D / "volumes.csv", ["half", "gas_growth", "margin", "printed"], V)
print("halves", len(out), "peer growths", len(P), "without growth", sum(r[2] is None for r in P), "volumes", len(V))
