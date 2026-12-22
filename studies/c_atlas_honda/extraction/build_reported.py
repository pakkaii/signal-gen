"""Build atlas_reported.csv from the report texts (run scan_reports.py first) and print every check.
Net sales = the 'Sales - net' / 'Sales' line of the profit or loss statement, printed in Rs '000."""
import csv
import datetime as dt
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
DATA = HERE / "data"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
# report file (without .pdf), kind, period end; the period end is checked against the statement's own heading
A, B = "2025_08_", "2025_11_"
Q1 = {2015: B + "Quarterly_Report_June_2015", 2016: B + "AHL-Quarterly-R-June-30-2016", 2017: B + "AHL-Quarterly-Report-June-30-2017",
      2018: B + "AHL-Q-Report-June-2018", 2019: B + "AHL-Q-Report-June-2019", 2020: B + "first-quarter-report-apr-june-2020",
      2021: A + "First-Quarter-Report---AprJune-2021", 2022: A + "First-Quarter-Report---AprJune-2022",
      2023: A + "First-Quarter-Report---AprJune-2023", 2024: A + "First-Quarter-Report---AprJune-2024",
      2025: A + "AHL-QR-June-30-2025-31-July", 2026: "2026_08_AHL-QR-June-30-2026-21-Aug"}
H1 = {2015: B + "half_yearly_report_2015-16", 2016: B + "A-Honda-H-Y-Sep-2016", 2017: B + "Half-Yearly-Report-2017",
      2018: B + "A-Honda-H-Y-Sep-2018", 2019: B + "half-yearly-report-2019-20", 2020: B + "AHL-HY-Sep-2020",
      2021: A + "Half-Yearly-Report-2021-22", 2022: A + "Half-Yearly-Report-2022-23", 2023: A + "Half-Yearly-Report-2023-24",
      2024: A + "Half-Yearly-Report-2024-25", 2025: B + "half-yearly-report-2024-25", 2026: "2026_12_01.AHL-QR-SEP-30-2026"}
N9 = {2015: B + "Quarterly-Report-Oct-Dec-2015", 2016: B + "Third-Quarter-report-Oct-Dec-2016", 2017: B + "AHL-Q-Report-Dec-2017",
      2018: B + "Honda-Qtrly-Oct-Dec-2018", 2019: B + "Honda-Q-R-Dec-2019", 2020: B + "AHL-Q-R-Dec-2020",
      2021: A + "Third-Quarter-Report---OctDec-2021", 2022: A + "Third-Quarter-Report---OctDec-2022",
      2023: A + "Third-Quarter-Report---OctDec-2023", 2024: A + "Third-Quarter-Report---OctDec-2024", 2025: "2026_02_AHL-QR-Dec-2025-13-Feb"}
FY = {2016: B + "annual_report_2016", 2017: B + "AHL-Annual-Report-2017", 2018: B + "AHL-Annual-Report-2018",
      2019: B + "integrated-report-2019", 2020: B + "integrated-report-2020", 2021: B + "integrated-report-2021",
      2022: A + "Integrated-Annual-Report-2022", 2023: A + "Integrated-Annual-Report-2023", 2024: A + "Integrated-Annual-Report-2024",
      2025: A + "Integrated-Annual-Report-2025", 2026: "2026_06_Integrated-Annual-Report-2026-01"}
END = {"Q1": "June 30", "H1": "September 30", "N9": "December 31", "FY": "March 31"}
NUM = r"(\d{1,3}(?:,\d{3})+)"
problems = []


def check(ok, msg):
    print("ok  " if ok else "MISMATCH", msg)
    if not ok:
        problems.append(msg)


def read(name, kind, year):
    pages = (DATA / (name + ".txt")).read_text(encoding="utf-8", errors="replace").split("\f")
    n = 4 if kind in ("H1", "N9") else 2
    pat = re.compile(r"^\W*Sales(?: *[-–] *net)?(?: +\d\d?)? +" + r"\s+".join([NUM] * n) + r"(?!\S)", re.M)
    hits = []
    for i, p in enumerate(pages, 1):
        if not re.search(r"cost\s+of\s+sales", p, re.I) or not re.search(r"earnings( / \(loss\))? per\s+share|per share *[-–] *basic", p, re.I):
            continue
        # annual reports also print six-year summaries: the statement itself has the note column and just two figures
        for m in pat.finditer(p):
            rest = p[m.end():].split("\n")[0]
            if kind == "FY" and re.search(NUM, rest):
                continue
            hits.append((i, [int(x.replace(",", "")) for x in m.groups()], p))
    assert len(hits) == 1, (name, [(h[0], h[1]) for h in hits])
    page, v, p = hits[0]
    head = re.search(END[kind].replace(" ", r"\s+") + r",?\s*" + str(year), p, re.I) is not None or \
        (re.search(END[kind].replace(" ", r"\s+"), p, re.I) and str(year) in p)
    check(bool(head), f"{name} p{page}: statement heading shows {END[kind]} {year}")
    full = "\n".join(pages)
    m = re.search(r"authori[sz]ed\s+for\s+issue\s+on\s+.{0,140}?([A-Z][a-z]+)\s+(\d{1,2}),.{0,140}?(20\d\d)", full, re.S)
    note = dt.datetime.strptime(" ".join(m.groups()), "%B %d %Y").date()
    others = set()
    for x in re.finditer(r"^\s*(?:dated?|karachi)\s*:\s*([A-Z][a-z]+)\s+(\d{1,2}),?\s*(20\d\d)", full, re.M | re.I):
        try:
            others.add(dt.datetime.strptime(" ".join(x.groups()), "%B %d %Y").date())
        except ValueError:
            pass
    check(note in others, f"{name}: note date {note}; dates by signatures {sorted(map(str, others))}")
    return {"file": name + ".pdf", "page": page, "v": v, "date": note}


R = {(k, y): read(n, k, y) for k, d in (("Q1", Q1), ("H1", H1), ("N9", N9), ("FY", FY)) for y, n in d.items()}
rows, val = [], {}


def add(q, date, v, first, r, page, how, note=""):
    val[q] = v
    rows.append([q, date, f"{v/1000:.3f}", first, r["file"], page, how, note])


# comparative-only quarters (2014Q2 to 2015Q1)
COMP = "Known only from a later comparative; date set to quarter end + 60 days"
plus60 = lambda y, m, d: (dt.date(y, m, d) + dt.timedelta(days=60)).isoformat()
a, h, n, f = R["Q1", 2015], R["H1", 2015], R["N9", 2015], R["FY", 2016]
add("2014Q2", plus60(2014, 6, 30), a["v"][1], "no", a, a["page"], "comparative column, quarter to June 2014", COMP)
add("2014Q3", plus60(2014, 9, 30), h["v"][1], "no", h, h["page"], "comparative quarter column, to September 2014", COMP)
add("2014Q4", plus60(2014, 12, 31), n["v"][1], "no", n, n["page"], "comparative quarter column, to December 2014", COMP)
add("2015Q1", plus60(2015, 3, 31), f["v"][1] - n["v"][3], "no", f, f["page"],
    f"comparative year to March 2015 {f['v'][1]} less comparative nine months to December 2014 {n['v'][3]} ({n['file']} p{n['page']}), Rs '000", COMP)
NOTE = {"2020Q4": "Notes say authorised 2021-01-29 (used); directors' report is dated 2021-01-28",
        "2025Q3": "File is named 2024-25 but is the half year to September 2025"}
for y in range(2015, 2027):
    for k, q in (("Q1", f"{y}Q2"), ("H1", f"{y}Q3"), ("N9", f"{y}Q4")):
        if (k, y) in R:
            r = R[k, y]
            add(q, r["date"].isoformat(), r["v"][0], "yes", r, r["page"], "quarter column", NOTE.get(q, ""))
    if ("FY", y + 1) in R:
        r, n = R["FY", y + 1], R["N9", y]
        add(f"{y+1}Q1", r["date"].isoformat(), r["v"][0] - n["v"][2], "yes", r, r["page"],
            f"year to March {y+1} {r['v'][0]} less nine months first printed {n['v'][2]} ({n['file']} p{n['page']}), Rs '000", "")

for y in range(2014, 2027):             # sums, for the year itself (first print) and, for 2014, the comparatives
    q2, q3, q4, q1 = (val.get(x) for x in (f"{y}Q2", f"{y}Q3", f"{y}Q4", f"{y+1}Q1"))
    s, o = (y, 0) if y > 2014 else (2015, 1)
    check(q2 + q3 == R["H1", s]["v"][2 + o], f"{y}: Q2+Q3 {q2+q3} v printed half year {R['H1', s]['v'][2+o]}")
    if q4:
        check(q2 + q3 + q4 == R["N9", s]["v"][2 + o], f"{y}: Q2+Q3+Q4 {q2+q3+q4} v printed nine months {R['N9', s]['v'][2+o]}")
    if q1 and y > 2014:
        check(q2 + q3 + q4 + q1 == R["FY", y + 1]["v"][0], f"{y}: four quarters v year to March {y+1} {R['FY', y+1]['v'][0]}")
for (k, y), r in sorted(R.items()):     # next year's comparatives
    p = R.get((k, y - 1))
    if p:
        for i, lab in ((0, "quarter/year"), (2, "cumulative")):
            if i < len(r["v"]):
                check(r["v"][i + 1] == p["v"][i], f"{k} {y-1} {lab}: first {p['v'][i]} v comparative {r['v'][i+1]}")

want = [f"{y}Q{q}" for y in range(2014, 2027) for q in (1, 2, 3, 4) if "2014Q2" <= f"{y}Q{q}" <= "2026Q3"]
rows.sort()
check([r[0] for r in rows] == want, f"{len(rows)} quarters, none missing")
QE = {"1": (3, 31), "2": (6, 30), "3": (9, 30), "4": (12, 31)}
gaps = sorted(((dt.date.fromisoformat(r[1]) - dt.date(int(r[0][:4]), *QE[r[0][-1]])).days, r[0]) for r in rows if r[3] == "yes")
print("days after quarter end, shortest:", gaps[:5], "longest:", gaps[-3:], "median:", gaps[len(gaps) // 2])
with open(HERE / "extraction" / "atlas_reported.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow("quarter,results_date,net_sales_m,first_printed,source_file,page,derivation,note".split(","))
    w.writerows(rows)
print("PROBLEMS:", *problems, sep="\n ")
