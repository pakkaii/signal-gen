"""revenue.csv: export revenue typed from each release (R$ million), then checked by script.
Check 1: the typed number stands in the text of its own release (or 'chart' = read from the picture by eye).
Check 2: it stands again in a LATER release (or the later value is shown). Check 3: quarters add up to the printed years.
Check 4: the release date typed in the older study stands in the release's text. Also copies tonnes and plan readings."""
import csv, re, glob, os
old = {r["quarter"]: r for r in csv.DictReader(open("../c_eternit/figures.csv", encoding="utf-8"))}
V = """2013Q1 28,2 chart in the Q4 2014 release
2013Q2 41,1 chart in the Q4 2014 release
2013Q3 39,7 chart in the Q4 2014 release
2013Q4 38,0 chart in the Q4 2014 release
2014Q1 41,8 chart in the Q4 2014 release
2014Q2 38,2 chart in the Q4 2014 release
2014Q3 41,7 chart in the Q4 2014 release
2014Q4 53,1
2015Q1 50,6
2015Q2 52,2
2015Q3 48,7
2015Q4 43,6
2016Q1 39,6
2016Q2 35,2
2016Q3 31,4
2016Q4 28,0
2017Q1 27,8 shown as 27,7 from 2018
2017Q2 39,6
2017Q3 33,3
2017Q4 38,7
2018Q1 36,4
2018Q2 30,1
2018Q3 35,4
2018Q4 43,7
2019Q1 21,6 first shown in the Q2 2019 release
2019Q2 0
2019Q3 0
2019Q4 4,7
2020Q1 11,0
2020Q2 29,7
2020Q3 40,2 chart is a picture, read by eye
2020Q4 52,8 chart is a picture, read by eye
2021Q1 63,0 chart is a picture, read by eye
2021Q2 76.780
2021Q3 57.656
2021Q4 71.316
2022Q1 66.973
2022Q2 102.574
2022Q3 104.882
2022Q4 98.731
2023Q1 91.153
2023Q2 82.253
2023Q3 96.985
2023Q4 93.855
2024Q1 78.025
2024Q2 90.370
2024Q3 119.458
2024Q4 96.907
2025Q1 69.774
2025Q2 108.968
2025Q3 111.276 shown as 111.275 in the chart and later
2025Q4 82.954
2026Q1 49.416
2026Q2 76.036
2026Q3 95.548"""
M = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
txt = {os.path.basename(f)[:6]: open(f, encoding="utf-8", errors="replace").read() for f in glob.glob("data/txt/*.txt")}
squeeze = lambda t: re.sub(r"(?<=\d) (?=[\d.,])|(?<=[.,]) (?=\d)", "", t)
names = sorted(txt); out = []; F = {}
for l in V.splitlines():
    q, v, *n = l.split(" ", 2); n = n[0] if n else ""; src = "2014Q4" if q < "2014Q4" else "2019Q2" if q == "2019Q1" else q
    x = float(v.replace(".", "").replace(",", ".")) / (1000 if "." in v else 1); F[q] = x
    pat = r"(?<![\d.,])" + re.escape(v) + r"(?![\d]|[.,]\d)"
    has = lambda r: bool(re.search(pat, txt[r]) or re.search(pat, squeeze(txt[r])))
    later = [r for r in names if r > src and has(r)][:3]
    d = old[src]["release_date"]; y, m, dd = d.split("-")
    date_ok = bool(re.search(rf"\b0?{int(dd)}[ºo°]? de {M[int(m)-1]}|\b{dd}/{m}/(?:20)?{y[2:]}|\b0?{int(dd)}\.? ?/{m}", re.sub(r"\s+", " ", txt[src]).lower()))
    if x: print(q, v, "own release:", has(src), "| later:", later, "| date", d, "in text:", date_ok)
    out.append([q, "" if not x else x, d, src, n if x else "mine shut", old[src]["link"]])
csv.writer(open("revenue.csv", "w", newline="", encoding="utf-8")).writerows([["quarter", "rm", "release_date", "read_in_release", "note", "link"]] + out)
csv.writer(open("tonnes.csv", "w", newline="", encoding="utf-8")).writerows([["quarter", "tonnes_k"]] + [[q, r["tonnes_k"]] for q, r in old.items()])
csv.writer(open("plan.csv", "w", newline="", encoding="utf-8")).writerows([["quarter", "reading", "tonnes_k", "source", "link"]] + [[r["quarter"], r["reading"], r["forecast"], r["source"], r["link"]] for r in csv.DictReader(open("../c_eternit/plan.csv", encoding="utf-8"))])
Y = {2013: 147.0, 2014: 174.8, 2015: 195.1, 2016: 134.2, 2017: 139.4, 2018: 145.6, 2020: 133.698, 2021: 268.738, 2022: 373.160, 2023: 364.246, 2024: 384.760, 2025: 372.971}
for y, t in Y.items():
    s = sum(F[f"{y}Q{k}"] for k in range(1, 5)); print(y, "adds to", round(s, 3), "printed", t, "" if abs(s - t) <= .11 else "CHECK")
print("9M26", round(sum(F[f"2026Q{k}"] for k in (1, 2, 3)), 3), "printed 221,0")
