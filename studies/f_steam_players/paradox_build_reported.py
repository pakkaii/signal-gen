"""Build reported/paradox_reported.csv from the saved Paradox report pages and PDFs.

Inputs (made by paradox_get_reports.py, paradox_extract_text.py, paradox_get_pdfs.py):
  data/paradox/reports_list.json   release timestamps (UTC) from the company's site
  data/paradox/text/<slug>.txt     the press-release text of each report
  data/paradox/pdf/<slug>.raw.txt  the report PDF as text
Figures, all in MSEK (million Swedish kronor):
  revenue_total            group revenue for the quarter
  revenue_pc               revenue from PC games (the "PC" row of the product-category note)
  revenue_steam            revenue "from one and the same platform - Steam" (segment note)
  revenue_single_customer  the older, narrower wording "from one and the same customer"
Nothing is estimated. Where a quarter was never stated on its own it is derived by subtraction
and the "derived" column says how.

Run: python -I paradox_build_reported.py
"""
import csv
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "data", "paradox")
BASE = "https://www.paradoxinteractive.com"
items = json.load(open(os.path.join(P, "reports_list.json"), encoding="utf8"))["items"]

MONTH_Q = {"march": "03-31", "june": "06-30", "september": "09-30"}


def period_of(slug):
    y = int(re.search(r"(20\d\d)", slug).group(1))
    for m, e in MONTH_Q.items():
        if "january-" + m in slug:
            return "%d-%s" % (y, e)
    if "year-end" in slug:
        return "%d-12-31" % y
    return None


def prev_year(p):
    return "%d%s" % (int(p[:4]) - 1, p[4:])


def num(s):
    return float(s.replace(",", "").replace(" ", ""))


reports = {}  # period_end -> dict
for it in sorted(items, key=lambda x: x["date"]):
    if it["informationType"] not in ("RPT", "KMK") or "correction" in it["slug"]:
        continue
    p = period_of(it["slug"])
    reports[p] = {"slug": it["slug"], "utc": it["date"], "date": it["date"][:10], "url": BASE + it["href"]}

rows = []


def add(period, fig, val, rdate, rsrc, derived, url, note):
    rows.append({"period_end": period, "figure_name": fig, "reported_value": val, "unit": "MSEK",
                 "release_date": rdate, "release_date_source": rsrc, "derived": derived,
                 "source_url": url, "note": note})


# ---------- 1. total revenue ----------
rx = re.compile(r"Revenues?(?: for the \w+ quarter)? amounted to (?:SEK |MSEK )?([\d.,]+) \((?:MSEK )?([\d.,]+)\)")
tot, tot_cmp = {}, {}
for p, r in reports.items():
    t = open(os.path.join(P, "text", r["slug"] + ".txt"), encoding="utf8").read().replace("­", "")
    m = rx.search(t)
    if not m:
        print("no quarter revenue sentence in", r["slug"])
        continue
    tot[p] = num(m.group(1).rstrip(".,"))
    tot_cmp[prev_year(p)] = (num(m.group(2).rstrip(".,")), p)
for p in sorted(tot):
    r = reports[p]
    chk = ""
    if p in tot_cmp:
        c, later = tot_cmp[p]
        if abs(c - tot[p]) < 0.6:
            chk = " Same figure given as the year-ago comparative in the %s report." % later
        else:
            chk = " NOTE: the %s report gives %.1f as the year-ago comparative (restated or rounded)." % (later, c)
    add(p, "revenue_total", tot[p], r["date"], "exact", "no", r["url"],
        "Group revenue for the quarter, stated in the report's first lines. Released %s UTC (company site timestamp)."
        % r["utc"][:16] + chk)

# 2015 and Q1 2016: the company listed on 31 May 2016; these quarters appear only as comparatives or by subtraction
h1_16, ye_16, q3_16 = reports["2016-06-30"], reports["2016-12-31"], reports["2016-09-30"]
add("2015-03-31", "revenue_total", 204.7, h1_16["date"], "exact",
    "yes: first six months of 2015 (386.7) minus second quarter 2015 (182.0)", h1_16["url"],
    "Both inputs are year-ago comparatives in the January-June 2016 report; the company was not listed in 2015 and "
    "issued no quarterly report then. Release date is the date of that 2016 report, not a 2015 release.")
add("2015-06-30", "revenue_total", 182.0, h1_16["date"], "exact", "no", h1_16["url"],
    "Year-ago comparative in the January-June 2016 report (company unlisted in 2015; no report at the time). "
    "Release date is that of the 2016 report.")
add("2015-09-30", "revenue_total", 90.5, q3_16["date"], "exact", "no", q3_16["url"],
    "Year-ago comparative in the January-September 2016 report (company unlisted in 2015). "
    "Release date is that of the 2016 report.")
add("2015-12-31", "revenue_total", 126.8, ye_16["date"], "exact", "no", ye_16["url"],
    "Year-ago comparative in the Year-end report 2016. The Year End Report 2015 (22 Feb 2016, before listing) gave "
    "only the full year, 604.0. Release date is that of the 2016 year-end report. "
    "Check: 204.7+182.0+90.5+126.8 = 604.0.")
add("2016-03-31", "revenue_total", 93.3, h1_16["date"], "exact",
    "yes: first six months of 2016 (328.2) minus second quarter 2016 (234.9)", h1_16["url"],
    "No January-March 2016 report is on the company's site (listing was 31 May 2016); whether the listing documents "
    "of May 2016 gave it earlier is unverified. 93.3 is confirmed as the year-ago comparative in the January-March 2017 report.")

# ---------- 2. PC revenue ----------
pc_direct, pc_cmp = {}, {}
for p, r in reports.items():
    f = os.path.join(P, "pdf", r["slug"] + ".raw.txt")
    if not os.path.exists(f):
        continue
    t = open(f, encoding="utf8", errors="replace").read()
    m = re.search(r"^PC ((?:-?\d[\d,]*[ ]?)+)\r?$", t, re.M)
    if not m:
        continue
    line = m.group(1).strip()
    if r["slug"] == "interim-report-january-march-2023":
        # numbers printed with spaces as thousands separators: "389 954 413 358 1 678 253"
        assert line.startswith("389 954 413 358"), line
        vals = [389954.0, 413358.0]
    else:
        vals = [num(x) for x in line.split()]
    scale = 1.0 if vals[0] < 2000 else 0.001  # 2026 Q2 and Q3 reports are in MSEK, earlier ones in KSEK
    pc_direct[p] = (round(vals[0] * scale, 3), "MSEK" if scale == 1.0 else "KSEK")
    pc_cmp[prev_year(p)] = (round(vals[1] * scale, 3), p)
for p in sorted(set(pc_direct) | set(pc_cmp)):
    if p in pc_direct:
        r = reports[p]
        v, u = pc_direct[p]
        chk = ""
        if p in pc_cmp and abs(pc_cmp[p][0] - v) > 0.6:
            chk = " NOTE: the %s report gives %.1f as the year-ago comparative." % (pc_cmp[p][1], pc_cmp[p][0])
        add(p, "revenue_pc", v, r["date"], "exact", "no", r["url"],
            "PC row of 'Group revenue divided into major product categories' in the report PDF (stated in %s). "
            "The other rows are console, mobile and other." % u + chk)
    else:
        v, later = pc_cmp[p]
        r = reports[later]
        if p == "2022-06-30":
            why = "the January-June 2022 PDF has no readable text layer"
        else:
            why = "the note first appeared in the January-September 2018 report"
        add(p, "revenue_pc", v, r["date"], "exact", "no", r["url"],
            "Year-ago comparative in the %s report (%s). Release date is that of the later report, so it is NOT the "
            "date this figure first became public." % (later, why))

# ---------- 3. Steam revenue (sentences read from the segment note of each PDF) ----------
C = ("Report wording: revenue 'from one and the same customer' (customer not named; the 2024 reports restate the 2023 "
     "comparatives upward under the wording 'one and the same platform', so this is a narrower measure than the Steam rows).")
S = ("Report wording: revenue 'from one and the same platform - Steam' (the 2024 reports up to June say only 'one and "
     "the same platform'; the name Steam is given from the January-September 2024 report on).")
CMP = " Year-ago comparative; release date is that of the later report."
steam = [
    ("2021-09-30", "revenue_single_customer", 180.8, "interim-report-january-september-2022", C + CMP),
    ("2021-12-31", "revenue_single_customer", 281.7, "year-end-report-january-december-2022", C + CMP),
    ("2022-03-31", "revenue_single_customer", 265.8, "interim-report-january-march-2023", C + CMP),
    ("2022-06-30", "revenue_single_customer", 279.6, "interim-report-january-june-2023", C + CMP),
    ("2022-09-30", "revenue_single_customer", 282.5, "interim-report-january-september-2022", C),
    ("2022-12-31", "revenue_single_customer", 412.8, "year-end-report-january-december-2022", C),
    ("2023-03-31", "revenue_single_customer", 280.0, "interim-report-january-march-2023", C),
    ("2023-06-30", "revenue_single_customer", 540.1, "interim-report-january-june-2023", C),
    ("2023-09-30", "revenue_single_customer", 323.2, "interim-report-january-september-2023", C),
    ("2023-12-31", "revenue_single_customer", 606.2, "year-end-report-january-december-2023", C),
    ("2023-03-31", "revenue_steam", 313.8, "interim-report-january-march-2024", S + CMP + " Restated from 280.0 'same customer'."),
    ("2023-06-30", "revenue_steam", 559.2, "interim-report-january-june-2024", S + CMP + " Restated from 540.1."),
    ("2023-09-30", "revenue_steam", 323.2, "interim-report-january-september-2024",
     S + CMP + " UNVERIFIED AS A STEAM FIGURE: it equals the old 'same customer' number and the nine-month comparative "
     "(1,143.3) was also left unrestated, while the restated full year 2023 (1,902.5) minus the other three restated "
     "quarters gives 311.3."),
    ("2023-12-31", "revenue_steam", 718.2, "year-end-report-january-december-2024", S + CMP + " Restated from 606.2."),
    ("2024-03-31", "revenue_steam", 380.6, "interim-report-january-march-2024", S),
    ("2024-06-30", "revenue_steam", 489.2, "interim-report-january-june-2024", S),
    ("2024-09-30", "revenue_steam", 370.4, "interim-report-january-september-2024", S),
    ("2024-12-31", "revenue_steam", 627.8, "year-end-report-january-december-2024",
     S + " Full year 2024 stated as 1,868.0 (annual report 2025: KSEK 1,868,033)."),
    ("2025-03-31", "revenue_steam", 380.5, "interim-report-january-march-2025", S),
    ("2025-06-30", "revenue_steam", 395.0, "interim-report-january-june-2025", S),
    ("2025-09-30", "revenue_steam", 340.8, "interim-report-january-september-2025", S),
    ("2025-12-31", "revenue_steam", 737.9, "year-end-report-january-december-2025",
     S + " Full year 2025 per annual report: KSEK 1,854,270, which is 84.6% of revenue of KSEK 2,191,918."),
    ("2026-03-31", "revenue_steam", 336.2, "interim-report-january-march-2026", S),
    ("2026-06-30", "revenue_steam", 461.0, "interim-report-january-june-2026",
     S + " Stated in whole MSEK from this report on ('generated through a single platform, Steam')."),
    ("2026-09-30", "revenue_steam", 375.0, "interim-report-january-september-2026", S + " Stated in whole MSEK."),
]
by_slug = {r["slug"]: r for r in reports.values()}
for p, fig, v, slug, note in steam:
    r = by_slug[slug]
    # check the number really is in that PDF's text
    t = open(os.path.join(P, "pdf", slug + ".raw.txt"), encoding="utf8", errors="replace").read()
    s = ("%.1f" % v) if v != int(v) or slug < "interim-report-january-june-2026" else "%d" % v
    s2 = "%d" % v
    found = ("MSEK " + s) in t.replace("\n", " ") or ("MSEK " + s2) in t.replace("\n", " ")
    if not found:
        print("WARNING: could not find", v, "in", slug)
    add(p, fig, v, r["date"], "exact", "no", r["url"],
        note + " Read from the segment note of the report PDF linked on the source page.")

order = {"revenue_total": 0, "revenue_pc": 1, "revenue_steam": 2, "revenue_single_customer": 3}
rows.sort(key=lambda x: (order[x["figure_name"]], x["period_end"]))
out = os.path.join(HERE, "reported", "paradox_reported.csv")
cols = ["period_end", "figure_name", "reported_value", "unit", "release_date", "release_date_source", "derived",
        "source_url", "note"]
with open(out, "w", newline="", encoding="utf8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
print(Counter(r["figure_name"] for r in rows))
for r in rows:
    flag = r["note"][r["note"].find("NOTE"):][:120] if "NOTE:" in r["note"] else ""
    print(r["period_end"], r["figure_name"], r["reported_value"], r["release_date"], r["derived"][:10], "|", flag)
