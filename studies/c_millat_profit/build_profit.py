"""Builds data/profit.csv (quarter, sales, gross_profit, authorised, note) from data/readings.csv by the frozen rule, and checks it."""
import csv, pathlib
H = pathlib.Path(__file__).resolve().parent
R = {}
for r in csv.DictReader(open(H / "data/readings.csv", encoding="utf8")):
    if r["gross"]: R[int(r["fy"]), r["period"], r["col"]] = (float(r["sales"]), float(r["gross"]), r["published"], r["file"], int(r["line"] or 0))
out = []
for fy in range(2008, 2028):
    for i, p in enumerate(("Q1", "H1", "9M", "FY")):
        q = f"{fy - 1}Q{3 + i}" if i < 2 else f"{fy}Q{i - 1}"; note = ""
        if p != "FY":
            r = R.get((fy, p, "quarter")) or (R.get((fy, p, "cum")) if p == "Q1" else None)
            if not r: continue
            s, g, d = r[:3]
        else:
            y, n = R.get((fy, "FY", "cum")), R.get((fy, "9M", "cum"))
            if not y and (fy + 1, "FY", "prior") in R:
                x = R[fy + 1, "FY", "prior"]; y = (x[0], x[1], f"{fy}-09-15"); note = "from the next year's comparative; date assumed"
            if not y or not n: continue
            s, g, d = y[0] - n[0], y[1] - n[1], y[2]
        out.append(dict(quarter=q, sales=round(s), gross_profit=round(g), authorised=d, note=note))
w = csv.DictWriter(open(H / "data/profit.csv", "w", newline="", encoding="utf8"), out[0].keys()); w.writeheader(); w.writerows(out)
print(len(out), "quarters", out[0]["quarter"], "to", out[-1]["quarter"], "| smallest margin %.1f%%, largest %.1f%%" % (min(100 * o["gross_profit"] / o["sales"] for o in out), max(100 * o["gross_profit"] / o["sales"] for o in out)))
print("three-month column against cumulative less the one before (difference as % of the quarter's gross profit, where over 0.1%):")
for (fy, p, c), r in sorted(R.items()):
    if p in ("H1", "9M") and c == "cum":
        b = R.get((fy, {"H1": "Q1", "9M": "H1"}[p], "cum")); q = R.get((fy, p, "quarter"))
        if b and q and abs(r[1] - b[1] - q[1]) > .001 * q[1]: print("  ", fy, p, "gross %.1f%%, sales %.1f%%" % (100 * ((r[1] - b[1]) / q[1] - 1), 100 * ((r[0] - b[0]) / q[0] - 1)))
print("first print against the comparative a year later (gross profit, cumulative, where over 0.5%):")
for (fy, p, c), r in sorted(R.items()):
    x = R.get((fy + 1, p, "prior"))
    if c == "cum" and x and abs(x[1] / r[1] - 1) > .005: print("  ", fy, p, "gross %+.1f%%, sales %+.1f%%" % (100 * (x[1] / r[1] - 1), 100 * (x[0] / r[0] - 1)))
