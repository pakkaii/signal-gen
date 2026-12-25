"""make_margins.py: writes margins.csv from the saved Quartr answer (Lenovo), the typed Xiaomi figures and the SEC company facts (HP)."""
import csv, json, pathlib, re
from datetime import date
H = pathlib.Path(__file__).resolve().parent
out = []
Q = "https://web.quartr.com/m/documents/"

# ---- Lenovo: fiscal year ends in March; 'Q2 2027' = July-September 2026
E = {}
for f in json.load(open(H / "data/quartr/lenovo_fin.json", encoding="utf-8"))["financials"]:
    e = E.setdefault(f["eventTitle"], {"rel": f["eventDate"][:10]})
    e.update({k: v["value"] for k, v in f["data"].items()})
    if f["financialType"] == "incomeStatement": e["url"] = f["reportUrl"]
def mil(v, cut=1e9):               # the tool mixes dollars and thousands of dollars: tell them apart by size
    return None if v is None else v / 1e6 if v > cut else v / 1e3
L = {}
for t, e in E.items():
    q, fy = int(t[1]), int(t[3:])
    end = {1: (fy - 1) * 100 + 6, 2: (fy - 1) * 100 + 9, 3: (fy - 1) * 100 + 12, 4: fy * 100 + 3}[q]
    if end >= 200506: L[end] = dict(rev=mil(e["totalRevenues"]), gp=mil(e["grossProfit"], 5e7), inv=mil(e.get("assets.inventory"), 5e7), rel=e["rel"], url=e["url"], note="")
# January-March quarters up to 2014: only the year is printed, so year less the three earlier quarters
for y in range(2006, 2015):
    e = L[y * 100 + 3]
    p = [L[(y - 1) * 100 + m] for m in (6, 9, 12)]
    r9, g9, note = sum(x["rev"] for x in p), sum(x["gp"] for x in p), "year less the first nine months"
    if y == 2008:                 # phones sold in January 2008: nine months without phones, as reprinted on 5 Feb 2009 (document 3958752, page 1)
        r9, g9, note = 12617.300, 1890.743, "year less nine months, both without the phone business sold in January 2008; nine months from the release of 5 February 2009"
        e["rel"] = "2009-02-05"
    e["rev"], e["gp"], e["note"] = e["rev"] - r9, e["gp"] - g9, note
for end in sorted(L):
    e = L[end]
    if end < 200509: continue
    assert 0.08 < e["gp"] / e["rev"] < 0.2, (end, e)
    if end == 200509: e["inv"] = None   # the tool's stock figure for this quarter is five times its neighbours: not used
    d = e["inv"] / (e["rev"] - e["gp"]) * 91.25 if e["inv"] else ""
    out.append(["lenovo", end, round(e["rev"], 3), round(e["gp"], 3), "", e["rel"], round(d, 1) if d else "", e["url"], e["note"]])

# ---- HP: first filing of each figure
def facts(t):
    o = {}
    for x in json.load(open(H / f"data/hp/{t}.json"))["units"]["USD"]:
        if not x.get("start"): continue
        n = (date.fromisoformat(x["end"]) - date.fromisoformat(x["start"])).days
        k = (int(x["end"][:4]) * 100 + int(x["end"][5:7]), round(n / 91.3))
        o.setdefault(k, []).append((x["filed"], x["val"], x["accn"]))
    return {k: min(v) for k, v in o.items()}
R, C = facts("Revenues"), facts("CostOfRevenue")
for (end, n) in sorted(R):
    if n != 1 or end < 201601: continue
    r, c = R[(end, 1)], C[(end, 1)]
    out.append(["hp", end, r[1] / 1e6, (r[1] - c[1]) / 1e6, "", r[0], "", "https://data.sec.gov/api/xbrl/companyconcept/CIK0000047217/us-gaap/Revenues.json", "filing " + r[2] + (" (cost first tagged " + c[0] + ")" if c[0] != r[0] else "")])
for y in range(2016, 2027):
    k, n = (y * 100 + 10, 4), (y * 100 + 7, 3)
    r, g = R[k][1] - R[n][1], (R[k][1] - C[k][1]) - (R[n][1] - C[n][1])
    out.append(["hp", y * 100 + 10, r / 1e6, g / 1e6, "", R[k][0], "", "https://data.sec.gov/api/xbrl/companyconcept/CIK0000047217/us-gaap/Revenues.json", "year less nine months; date is the annual report's, results came out some weeks earlier"])

# ---- Xiaomi: smartphone gross margin as printed (typed from the pages named)
X = """201803 5.8 2018-08-22 2492575 15 printed beside the next quarter
201806 6.7 2018-08-22 2492575 15
201809 6.1 2018-11-19 239520 16
201812 6.1 2019-03-19 2492512 18
201903 3.3 2019-05-20 2492497 16
201906 8.1 2019-08-20 2492458 16
201909 9.0 2019-11-27 2492448 17
201912 7.8 2020-03-31 2492420 24
202003 8.1 2020-05-20 2492307 16
202006 7.2 2020-08-26 2492287 16
202009 8.4 2020-11-24 2492252 24 read as the comparison in the next release
202012 10.5 2021-03-24 2492252 24
202103 12.9 2021-05-26 239498 16
202106 11.8 2021-08-25 2492210 17
202109 12.8 2021-11-23 239494 18
202112 10.1 2022-03-22 2492207 30
202203 9.9 2022-05-19 239490 12
202206 8.7 2022-08-19 2492168 17
202209 8.9 2022-11-23 239486 17
202212 8.2 2023-03-24 2492154 22
202303 11.2 2023-05-24 2492134 16
202306 13.3 2023-08-29 2492131 17
202309 16.6 2023-11-20 2492098 19
202312 16.4 2024-03-19 2492051 16
202403 14.8 2024-05-23 377531 15
202406 12.1 2024-08-21 2334117 24
202409 11.7 2024-11-18 1784925 14
202412 12.0 2025-03-18 1871574 29
202503 12.4 2025-05-27 1958255 23
202506 11.5 2025-08-19 2084620 23
202509 11.1 2025-11-18 2301979 23
202512 8.3 2026-03-24 3157221 33
202603 10.1 2026-05-26 3391560 21
202606 8.5 2026-08-18 3693234 21
202609 9.2 2026-11-24 4030165 22"""
for l in X.splitlines():
    e, g, rel, doc, pg, *n = l.split(" ")
    out.append(["xiaomi", e, "", "", g, rel, "", Q + doc, f"page {pg}" + (", " + " ".join(n) if n else "")])
w = csv.writer(open(H / "margins.csv", "w", newline="", encoding="utf-8"))
w.writerow(["company", "period_end", "revenue", "gross_profit", "margin", "release_date", "stock_days", "source", "note"])
w.writerows(out)
print(len(out))
