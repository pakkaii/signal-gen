"""Builds revenue.csv and printed.csv (from the results announcements, first printed), passengers.csv and vintages.csv (from the DATA.GOV.HK files)."""
import csv, datetime as dt, pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
docs = [r for r in csv.DictReader(open("documents.csv", encoding="utf-8")) if r["kind"] == "results" and "2012" <= r["date"] and r["date"] != "2023-08-18"]
P = {}; rows = []
for r in docs:
    f = f"data/{r['file']}"; pages = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace").split("\f")
    y = int(r["date"][:4]); per = f"{y}H1" if r["date"][5:7] == "08" else f"{y - 1}FY"; got = []
    for i, p in enumerate(pages, 1):
        t = re.sub(r"\s+", " ", p)
        for m in re.finditer(r"(?<!on-f)are revenue for (the first half of|the six months ended 30 June|the year|\d{4}).{0,90}?(?:to|was) HK\$([\d,]+\.\d) million", t):
            if m[1].isdigit() and int(m[1]) != int(per[:4]): continue
            got.append((float(m[2].replace(",", "")), i))
    assert len(got) == 2 and got[0][0] > got[1][0], (r["date"], got)
    note = None
    for p in pages:
        for l in p.splitlines():
            n = re.search(r"Fare revenue from franchised public bus(?: services)?\s+([\d,.]+)", l)
            if n and note is None: note = float(n[1].replace(",", "")); note = note / 1000 if note > 100000 else note
    note = {"2017FY": 7280.93, "2018FY": 7385.055}.get(per, note)      # columns slip in the text of these two pages; read by eye from page 2
    P[per] = (got[0][0], got[1][0], r["date"]); rows.append([per, *[x for g in got for x in g], note, r["date"], r["time_hkt"], r["link"]])
with open("printed.csv", "w", newline="", encoding="utf-8") as h: w = csv.writer(h); w.writerow(["period", "kmb", "kmb_page", "lwb", "lwb_page", "note_line_total", "release_date", "time_hkt", "link"]); w.writerows(rows)
with open("revenue.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h); w.writerow(["half", "kmb", "lwb", "release_date", "how"])
    for y in range(2012, 2027):
        a, b = P[f"{y}H1"], P.get(f"{y}FY"); w.writerow([f"{y}H1", a[0], a[1], a[2], "printed"])
        if b: w.writerow([f"{y}H2", round(b[0] - a[0], 1), round(b[1] - a[1], 1), b[2], "year less January to June"])
for r in rows: print(r[:8], "" if r[5] is None or abs(r[1] + r[3] - r[5]) < 0.2 else f"  note line differs: {r[1] + r[3]:.1f} v {r[5]}")
# passengers
def read(f, col="PAX"): return {(r["TTD_PTO_CODE"], r["YR_MTH"]): r[col] for r in csv.DictReader(open(f, encoding="utf-8-sig")) if r["TTD_PTO_CODE"] in ("KMB", "LWB")}
vf = {p.stem: read(p) for p in sorted(pathlib.Path("data/vintages").glob("*.csv"))}; vf["today"] = read("data/csv/table21_eng.csv")
x = read("data/csv/table23_eng.csv", "PAX_CROSS_HARBOUR"); vf["cross"] = {k: v for k, v in x.items() if k[0] == "KMB"}
used = {}; vin = []
for y in range(2013, 2027):
    for k in (1, 2):
        h = f"{y}H{k}"
        if h < "2013H2" or h > "2026H1": continue
        fd = dt.date(y, 8, 5) if k == 1 else dt.date(y + 1, 3, 5); last = f"{y}05" if k == 1 else f"{y}12"; rule = 5 if k == 1 else 6
        if h < "2020H1": v = "20200317-1741"; n = rule; proof = "timetable"; note = "archive starts later"
        else:
            c = [t for t in vf if t[:2] == "20" and t[:8] <= fd.strftime("%Y%m%d")]; v = max(c); new = max(m for _, m in vf[v])
            if h == "2026H1": v = "20261029-2247"; n = rule; proof = "timetable"; note = "archive gap 29 June to 29 October 2026; numbers from the first copy after it"
            else: n = min(rule, int(new[4:]) - (0 if k == 1 else 6)); proof = "archive copy"; note = f"newest month in the copy {new}"
        if h == "2017H2": proof = "file stamp"; note = "December 2017 digest file stamped 28 February 2018"
        if h == "2019H2": proof = "archive copy (table 5.2 of the same digest)"; note = "copy of 3 March 2020 held December 2019"
        vin.append([h, v, n, fd, proof, note])
with open("vintages.csv", "w", newline="", encoding="utf-8") as h: w = csv.writer(h); w.writerow(["half", "vintage", "months_used", "forecast_date", "proof", "note"]); w.writerows(vin)
need = sorted({v[1] for v in vin}) + ["today", "cross"]
with open("passengers.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h); w.writerow(["vintage", "operator", "month", "thousand"])
    for v in need: w.writerows([v, o, m, vf[v][o, m]] for o, m in sorted(vf[v]))
for v in vin: print(v)
print("revisions of a month between copies (thousand):")
for v in need[:-2]:
    d = [(k, float(a), float(vf["today"][k])) for k, a in vf[v].items() if abs(float(a) - float(vf["today"][k])) > 0.0015]; print(" ", v, len(vf[v]), "values,", len(d), "differ", d[:4])
