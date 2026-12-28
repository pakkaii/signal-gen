"""Writes ebitdaf.csv, guidance.csv and data/costs.csv from figures read in the company's own papers (saved by studies/c_meridian),
and checks that every figure stands on a page of the paper named, on or near a line about EBITDAF or costs. Prints where."""
import csv, pathlib, re
H = pathlib.Path(__file__).resolve().parent; T = H.parent / "c_meridian/data/txt"
# period, first half or full year as printed, paper, printed, kind
H1 = [("2011H1", 353.3, "H1_2012_mediab", "2012-02-16", "comparative"), ("2012H1", 294.3, "H1_2012_mediab", "2012-02-16", "first print"), ("2013H1", 277.1, "H1_2013_media", "2013-02-25", "first print"),
      ("2014H1", 268.2, "H1_2015_pres", "2015-02-18", "comparative"), ("2015H1", 324.3, "H1_2015_rep12", "2015-02-18", "first print"), ("2016H1", 332, "H1_2016_media", "2016-02-24", "first print"),
      ("2017H1", 352, "H1_2017_rep12", "2017-02-22", "first print"), ("2018H1", 329, "H1_2018_media", "2018-02-21", "first print"), ("2019H1", 389, "H1_2019_fs", "2019-02-20", "first print"),
      ("2020H1", 465, "H1_2020_pres", "2020-02-26", "first print"), ("2021H1", 422, "H1_2021_pres", "2021-02-24", "first print"), ("2022H1", 394, "H1_2022_comm", "2022-02-23", "first print, New Zealand business only: Australia shown as sold"),
      ("2023H1", 425, "H1_2023_comm", "2023-03-01", "first print"), ("2024H1", 443, "H1_2024_comm", "2024-02-28", "first print"), ("2025H1", 257, "H1_2025_comm", "2025-02-26", "first print"), ("2026H1", 506, "H1_2026_pres", "2026-02-25", "first print")]
FY = {2011: (659.9, "H2_2012_media", "2012-08-13", "comparative"), 2012: (476.6, "H2_2012_media", "2012-08-13", "first print"), 2013: (584.8, "H2_2013_media", "2013-08-12", "first print"), 2014: (585.3, "H1_2015_pres", "2015-02-18", "comparative"),
      2015: (618, "H2_2015_pres", "2015-08-19", "first print"), 2016: (650, "H2_2016_pres", "2016-08-24", "first print"), 2017: (653, "H2_2017_pres", "2017-08-24", "first print"), 2018: (666, "H2_2018_media", "2018-08-22", "first print"),
      2019: (838, "H2_2019_pres", "2019-08-26", "first print"), 2020: (854, "H2_2020_pres", "2020-08-26", "first print"), 2021: (729, "H2_2021_pres", "2021-08-25", "first print"), 2022: (709, "H2_2022_pres", "2022-08-24", "first print"),
      2023: (783, "H2_2023_pres", "2023-08-29", "first print"), 2024: (905, "H2_2024_pres", "2024-08-28", "first print"), 2025: (611, "H2_2025_pres", "2025-08-27", "first print"), 2026: (1051, "H2_2026_pres", "2026-08-26", "first print")}
def where(v, doc):
    s = f"{v:,.1f}" if v != int(v) else f"{v:,.0f}"; out = []
    for i, p in enumerate((T / f"results_{doc}.txt").read_text(encoding="utf-8").split("\f"), 1):
        if "EBITDAF" in p and re.search(rf"(?<![\d.,]){re.escape(s)}(?![\d]|[.,]\d)", p): out.append(i)
    return out
rows = []; first = {}
for p, v, d, dt, k in H1:
    first[p] = v; w = where(v, d); rows.append((p, v, dt, k, d, w[0] if w else "NOT FOUND", "as printed"))
for y, (v, d, dt, k) in FY.items():
    w = where(v, d); rows.append((f"{y}H2", round(v - first[f"{y}H1"], 1), dt, k, d, w[0] if w else "NOT FOUND", f"year {v} less first half {first[f'{y}H1']}"))
rows.sort()
with open(H / "ebitdaf.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["period", "ebitdaf_nzd_m", "printed", "kind", "paper", "pdf_page", "how"]); w.writerows(rows)
for r in rows: print(*r)
# the monthly table's line 'Employee and Operating Costs', read straight from the reports into data/ (private table, never typed here)
import sys
sys.dont_write_bytecode = True; sys.path.insert(0, str(H.parent / "c_meridian"))
import extract as x
out = []
PRINTED = dict(re.findall(r"(m_\d{4})='(\d{4}-\d\d-\d\d)'", (H.parent / 'c_meridian/make_lines.py').read_text(encoding='utf-8')))
for n, day in PRINTED.items():
    if n < "m_1906": continue
    for pg, s in x.text_rows(n):
        if re.match(r"Employee and Operating", s):
            v = x.nums(re.sub(r"\*", "", s.split(")", 1)[1]))
            if len(v) == 6: out.append((n[2:], 6 if n.endswith("12") else 12, v[4], v[5], day, f"page {pg}")); break
    else: print("COST LINE NOT FOUND", n)
# first half of the year to June 2019: three cost lines of the interim statements of 20 February 2019, group column, this year and last
t = (T / "results_H1_2019_fs.txt").read_text(encoding="utf-8"); a = b = 0
for name in ("Employee expenses", "Electricity metering expenses", "Other operating expenses"):
    m = [re.findall(r"\((\d+)\)", l)[-2:] for l in t.split("\n") if l.startswith(name) and len(re.findall(r"\(\d+\)", l)) >= 4][0]; a += int(m[0]); b += int(m[1])
out.insert(0, ("1812", 6, a, b, "2019-02-20", "interim statements, segment note"))
with open(H / "data/costs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["report", "span", "this_year", "last_year", "printed", "where"]); w.writerows(out)
print(len(out), "cost rows")
with open(H / "guidance.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["period", "rival_ebitdaf_nzd_m", "printed", "what", "document"])
    w.writerow(["2015H2", 265.8, "2013-09-20", "Prospectus forecast of EBITDAF for the year to June 2015: 590.1, less 324.3 reported for the first half", "Meridian offer document 2013, income statement FY2011 to FY2015F"])
    w.writerow(["2014 (year)", "", "2014-02-18", "Results day February 2014: the year to June 2014 would beat the prospectus by about 7% if inflows match it. Only for January to June 2014, which is not scored", "https://web.quartr.com/m/sources/s62221563904"])
    w.writerow(["2027H1", 520.0, "2026-08-26", "First yearly guidance ever: 1,040 to 1,120 for the year to June 2027; middle 1,080 x last year's first-half share (506 of 1,051)", "https://web.quartr.com/m/sources/s46393713274"])
