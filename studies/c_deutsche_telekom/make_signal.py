"""make_signal.py: signal.csv from T-Mobile US's data file at data.sec.gov (first-filed values) and the ECB's daily rates."""
import csv, datetime as dt, io, json, pathlib, zipfile
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
d = json.load(open(D / "tmus_facts.json", encoding="utf8"))["facts"]["us-gaap"]
TAGS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]
first = {}                                              # (start, end) -> earliest filed value under any of the tags
for tag in TAGS:
    for x in d[tag]["units"]["USD"]:
        if "start" not in x: continue
        k = (x["start"], x["end"])
        if k not in first or x["filed"] < first[k][1]: first[k] = (x["val"], x["filed"], tag, x["form"])
fx = {}
z = zipfile.ZipFile(D / "eurofxref-hist-2026-12-23.zip")
for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())):
    if r["USD"] not in ("", "N/A"): fx[r["Date"]] = float(r["USD"])
out = []
for y in range(2013, 2027):
    for q, (s, e) in enumerate([("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")], 1):
        a, b = f"{y}-{s}", f"{y}-{e}"
        if (y, q) > (2026, 3): continue
        how, v = "quarter as filed", first.get((a, b))
        fy, nm = first.get((f"{y}-01-01", b)), first.get((f"{y}-01-01", f"{y}-09-30"))
        if q == 4 and fy and nm and (v is None or v[1] > fy[1]): v, how = (fy[0] - nm[0], fy[1], fy[2], fy[3]), "year less nine months"
        r = [x for k, x in fx.items() if a <= k <= b]
        if v: out.append([b, v[0], v[1], v[3], v[2], how, round(sum(r) / len(r), 6), len(r)])
with open(H / "signal.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow(["quarter_end", "tmus_revenue_usd", "filed", "form", "tag", "how", "usd_per_eur", "rate_days"]); w.writerows(out)
print(len(out), "quarters;", out[0][0], "to", out[-1][0]); print({o[5] for o in out}, min(o[7] for o in out))
