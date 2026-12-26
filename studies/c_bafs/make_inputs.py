"""make_inputs.py: writes flights.csv from data/traffic.csv (read_traffic.py) and prints the fingerprint of every input. The company's own figures stand in
data/ (local only, its terms allow personal use): data/company_figures.py holds them with document and page. No forecast is computed."""
import csv, datetime as dt, pathlib, re, warnings
import pandas as pd
warnings.filterwarnings("ignore"); H = pathlib.Path(__file__).resolve().parent; A = H.parent / "c_aot"
D = dt.date.fromisoformat
def qe(y, q): return dt.date(y, *[(3, 31), (6, 30), (9, 30), (12, 31)][q - 1])
def out(n, head, rs):
    with open(H / n, "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(head.split()); w.writerows(rs)
C = ["air_bkk_int", "air_bkk_dom", "air_dmk_int", "air_dmk_dom", "pax_bkk_int", "pax_bkk_dom", "pax_dmk_int", "pax_dmk_dom"]
lm = {}
for r in csv.DictReader(open(A / "requests_log.csv", encoding="utf-8")):
    if r["last_modified"]: lm[r["saved_as"].split("/")[-1]] = dt.datetime.strptime(r["last_modified"][5:16], "%d %b %Y").date()
Y = {}
for r in csv.DictReader(open(H / "data" / "traffic.csv", encoding="utf-8")):
    m = re.search(r"Fiscal Year (\d{4})(?:[^\d(]{1,4}(\d+) Month)?", r["title"])
    if not m or "LCC" in r["title"]: continue
    y, n = int(m[1]), int(m[2] or 12); day = r["file"][:8]; d = D(f"{day[:4]}-{day[4:6]}-{day[6:]}")
    if n % 3: continue
    p = qe(y - 1, 4) if n == 3 else qe(y, n // 3 - 1); assert 0 < (d - p).days < 75, r["file"]
    s = lm.get(r["file"], d); Y[p] = ([int(r[c]) for c in C], s if (s - d).days > 3 else d, r["file"])
rows = {}
for p, (v, d, f) in sorted(Y.items()):
    if p.month == 12: rows[p] = [p] + v + [d, "file for the quarter", f]
    else:
        a = qe(p.year, (p.month // 3) - 1) if p.month > 3 else qe(p.year - 1, 4)
        if a in Y: rows[p] = [p] + [x - z for x, z in zip(v, Y[a][0])] + [d, "fiscal year to date less the file before", f]
def book(f, y):
    o = {}
    for s in ("BKK", "DMK"):
        d = pd.read_excel(A / "data" / "books" / f, sheet_name=s, header=None)
        for i in range(len(d)):
            for j in range(d.shape[1]):
                t = str(d.iat[i, j]).strip().upper(); k = {"INTERNATIONAL AIRCRAFT MOVEMENT": "int", "DOMESTIC AIRCRAFT MOVEMENT": "dom"}.get(t); kp = {"INTERNATIONAL PASSENGER": "int", "DOMESTIC PASSENGER": "dom"}.get(t)
                if not k and not kp: continue
                c0 = next(c for c in range(j, j + 16) if re.fullmatch(rf"FY ?{y}", str(d.iat[i + 2, c]).strip()))
                tc = next(c for c in range(c0, c0 + 6) if str(d.iat[i + 4, c]).strip().upper() == "TOTAL")
                for q, lab in ((1, r"JAN\.? ?- ?MAR"), (2, r"APR\.? ?- ?JUN"), (3, r"JUL\.? ?- ?SEP")):
                    r = next(r for r in range(i + 5, i + 25) if re.match(lab, str(d.iat[r, j]).strip().upper())); o[("air" if k else "pax", s.lower(), k or kp, q)] = int(d.iat[r, tc])
    return o
b = book("20131016-AOT-FY2013-Sep.xlsx", 2013)
for q in (1, 2, 3): rows[qe(2013, q)] = [qe(2013, q)] + [b[(*c.split("_"), q)] for c in C] + ["", "workbook, year-ago base only", "20131016-AOT-FY2013-Sep.xlsx"]
out("flights.csv", " ".join(["period_end"] + C + ["forecast_date", "how", "source"]), [rows[p] for p in sorted(rows)])
print("flight quarters", len(rows), [str(p) for p in sorted(rows)]); t = [sum(b[("air", s, k, q)] for q in (1, 2, 3)) for s in ("bkk", "dmk") for k in ("int", "dom")]; print("Jan-Sep 2013 workbook", t, "against the file 173505 45236 30989 73227")
import hashlib
with open(H / "input_fingerprints.txt", "w", encoding="utf-8") as f:
    for n in ("data/litres.csv", "data/service.csv", "data/guidance.csv", "data/part.csv", "flights.csv"):
        x = (H / n).read_bytes(); f.write(f"{n} rows {len(x.splitlines()) - 1} sha256 {hashlib.sha256(x).hexdigest()}\n")
print((H / "input_fingerprints.txt").read_text())
