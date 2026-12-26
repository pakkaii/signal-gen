"""Builds data/revenue.csv (local) and release_dates.csv. first = first print; 2012 on the basis restated for the 2013 accounting change (see frozen_amendment.json)."""
import csv, datetime as dt, hashlib, json, pathlib, re, subprocess, sys, openpyxl
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; D = H / "data"
w = openpyxl.load_workbook(D / "serie.xlsx", data_only=True); a, k, e = w["Auto"], w["Consolidado"], w["Estimativas"]
def series(s, row):
    o = {}
    for c in range(3, s.max_column + 1):
        h = str(s.cell(5, c).value or "")
        if re.fullmatch(r"[1-4]T\d\d", h): o[f"20{h[2:]}Q{h[0]}"] = float(s.cell(row, c).value)
    return o
net, group = series(a, 11), series(k, 10)
AS = {"2012Q1": 270347, "2012Q2": 316890, "2012Q3": 365055, "2012Q4": 370291}      # printed in 2012, joint ventures included
EST = {}
for y, row in ((2018, 63), (2019, 99), (2024, 267), (2025, 289)):
    v = [(e.cell(4, c).value, e.cell(row, c).value) for c in range(3, e.max_column + 1) if hasattr(e.cell(4, c).value, "year") and isinstance(e.cell(row, c).value, (int, float))]
    v = [x for x in v if x[0] <= dt.datetime(y, 12, 31) and x[1]]; EST[f"{y}Q4"] = v[-1][1] * (1 if v[-1][1] > 1e5 else 1000); print("analysts", y, "column", v[-1][0].strftime("%Y-%m"), "plausible" if .7 < EST[f"{y}Q4"] / sum(group[f"{y}Q{i}"] for i in (1, 2, 3)) / 1.33 < 1.4 else "CHECK UNIT")
with open(D / "revenue.csv", "w", newline="", encoding="utf-8") as g:
    o = csv.writer(g); o.writerow(["quarter", "first", "workbook", "asprinted", "group_net", "analysts_year"])
    for q in net: o.writerow([q, net[q], net[q], AS.get(q, net[q]), group.get(q, ""), EST.get(q, "")])
print(len(net), "quarters", min(net), max(net), "zero or missing:", [q for q in net if not net[q]])
MES = dict(zip("janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(), range(1, 13)))
Q = {"2018Q1": "2018-05-09", "2018Q2": "2018-08-08", "2018Q3": "2018-11-09", "2018Q4": "2019-03-20", "2019Q1": "2019-05-06", "2019Q2": "2019-08-08", "2019Q3": "2019-11-08", "2024Q1": "2024-05-07", "2024Q2": "2024-08-06",
     "2024Q3": "2024-11-04", "2024Q4": "2025-03-11", "2025Q1": "2025-05-06", "2025Q2": "2025-08-04", "2025Q3": "2025-11-04", "2025Q4": "2026-03-09", "2026Q1": "2026-05-04", "2026Q2": "2026-08-03", "2026Q3": "2026-11-04"}
M = {f"{d['file_year']}Q{d['file_quarter']}": d["file_published_date"][:10] for d in json.loads((D / "catalogue.json").read_text(encoding="utf-8"))["data"]["document_metas"]}
R = []
for q in net:
    if q < "2013Q2" or "2020" <= q[:4] <= "2023": continue
    y, n = int(q[:4]), int(q[5]); end = dt.date(y + (n == 4), 1 if n == 4 else 3 * n + 1, 1) - dt.timedelta(1); fc = (end + dt.timedelta(20))
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "-l", "3", str(D / "releases" / f"{q}.pdf"), "-"], capture_output=True).stdout.decode("utf8", "replace").lower()
    ds = sorted({dt.date(int(c), MES[b], int(a)) for a, b, c in re.findall(r"(\d{1,2})º? de ([a-zç]+) de (20\d\d)", t) if b in MES})
    ds = [d for d in ds if 5 < (d - end).days < 120]
    c = {"release text": ds[0] if ds else None, "Quartr": dt.date.fromisoformat(Q[q]) if q in Q else None, "company's list": dt.date.fromisoformat(M[q]) if 20 < (dt.date.fromisoformat(M[q]) - end).days < 120 else None}
    c = {x: v for x, v in c.items() if v}
    if not c: print(q, "no date found"); R.append([q, fc, "", "", ""]); continue
    s = min(c, key=c.get); R.append([q, fc, c[s], (c[s] - fc).days, s + " (earliest of " + str(len(c)) + ")"])
with open(H / "release_dates.csv", "w", newline="", encoding="utf-8") as g: o = csv.writer(g); o.writerow(["quarter", "forecast_date", "release_date", "lead_days", "date_from"]); o.writerows(R)
for i in (1, 2, 3, 4): L = [r[3] for r in R if r[0][5] == str(i) and r[3] != ""]; print("Q", i, "lead", min(L), "to", max(L), "n", len(L))
with open(H / "local_files.sha256", "w", encoding="utf-8", newline="\n") as g:
    for f in ("serie.xlsx", "revenue.csv", "market.csv", "sgs_7384.json", "sgs_7385.json", "sgs_1380.json"): g.write(hashlib.sha256((D / f).read_bytes()).hexdigest() + "  data/" + f + "\n")
