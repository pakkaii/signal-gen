"""Nucor's partner line by calendar quarter, first-filed values, and yen per dollar -> signal.csv
Fourth quarter = year (first 10-K) less nine months (first 10-Q). No amounts are printed, only coverage."""
import csv, datetime as dt, io, json, pathlib, zipfile
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
U = json.load(open(D / "nucor.json", encoding="utf8"))["units"]["USD"]
first = {}
for x in U:
    k = (x["start"], x["end"])
    if k not in first or x["filed"] < first[k]["filed"]: first[k] = x
def days(k): return (dt.date.fromisoformat(k[1]) - dt.date.fromisoformat(k[0])).days
def near(e):                                        # Nucor's quarters end on the Saturday nearest the calendar quarter end
    e = dt.date.fromisoformat(e)
    c = [dt.date(y, m, d) for y in (e.year - 1, e.year, e.year + 1) for m, d in ((3, 31), (6, 30), (9, 30), (12, 31))]
    b = min(c, key=lambda q: abs((q - e).days)); return b if abs((b - e).days) <= 7 else None
three, ytd = {}, {}
for k, x in first.items():
    q = near(k[1])
    if not q: continue
    n = days(k)
    if 80 <= n <= 100: three[q] = x
    if 170 <= n <= 190 or 260 <= n <= 285 or 355 <= n <= 375: ytd[q] = x
fx = {}
z = zipfile.ZipFile(D / "eurofxref-hist-2026-12-23.zip")
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf8")):
    try: j, u = float(r["JPY"]), float(r["USD"])
    except ValueError: continue
    d = dt.date.fromisoformat(r["Date"]); q = (d.year, (d.month - 1) // 3); fx.setdefault(q, []).append(j / u)
out = []
for y in range(2009, 2027):
    for m, d in ((3, 31), (6, 30), (9, 30), (12, 31)):
        q = dt.date(y, m, d)
        if q > dt.date(2026, 9, 30): continue
        v = f = how = acc = ""
        if q in three and m != 12: v, f, how, acc = three[q]["val"], three[q]["filed"], "as filed", three[q]["accn"]
        elif m == 12 and q in ytd and dt.date(y, 9, 30) in ytd:
            v = ytd[q]["val"] - ytd[dt.date(y, 9, 30)]["val"]; f, how, acc = ytd[q]["filed"], "year less nine months", ytd[q]["accn"]
        elif m == 12 and q in three: v, f, how, acc = three[q]["val"], three[q]["filed"], "as filed", three[q]["accn"]
        r = fx[(y, m // 3 - 1)]
        out.append([q, v, f, how, acc, round(sum(r) / len(r), 4)])
with open(H / "signal.csv", "w", newline="", encoding="utf8") as g:
    w = csv.writer(g); w.writerow(["calendar_quarter_end", "nucor_partner_line_usd", "filed", "how", "accession", "yen_per_dollar"]); w.writerows(out)
print("quarters with a value:", sum(1 for o in out if o[1] != ""), "| missing:", [str(o[0]) for o in out if o[1] == ""])
lag = [(dt.date.fromisoformat(o[2]) - o[0]).days for o in out if o[1] != ""]
print("filed this many days after the quarter: smallest", min(lag), "largest", max(lag))
print("filed late:", [(str(o[0]), o[2]) for o in out if o[1] != "" and (dt.date.fromisoformat(o[2]) - o[0]).days > 65])
