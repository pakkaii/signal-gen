"""Checks on extraction/*.csv: quarters v printed years, months v printed totals and quarterly notices, date coverage."""
import csv
import datetime as dt
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_extraction import cumulative, results_date  # noqa: E402
from parse_monthly import load  # noqa: E402
from parse_news import items  # noqa: E402

X = HERE / "extraction"
R = {r["quarter"]: r for r in csv.DictReader(open(X / "uss_reported.csv", encoding="utf-8"))}
M = {r["month"]: r for r in csv.DictReader(open(X / "uss_monthly.csv", encoding="utf-8"))}
COL = ("segment_sales_m", "consign_fee_m", "completion_fee_m", "buyer_fee_m")
print("year: printed year less sum of quarters, sales/consignment/completion/buyer")
for fy in range(2014, 2027):
    qs = [f"{fy - 1}Q2", f"{fy - 1}Q3", f"{fy - 1}Q4", f"{fy}Q1"]
    print(" ", fy, [c - sum(int(R[q][k]) for q in qs) for c, k in zip(cumulative(fy, 4), COL)])
for q, r in R.items():
    v = [int(r[k]) for k in COL]
    assert sum(v[1:]) < v[0], q
print("fee lines together below segment sales in all", len(R), "quarters")
own, prior, tot, _ = load()
for fy, t in tot.items():
    s = tuple(sum(v[i] or 0 for v in own.values() if v[2] == fy) for i in (0, 1))
    assert fy == 2027 or s == t, (fy, s, t)
print("months sum to printed yearly total in", len([f for f in tot if f < 2027]), "years; latest page to date:", tot.get(2027))
print("months changed on the next year's page:", [k for k in own if k in prior and None not in own[k][:2] and None not in prior[k] and prior[k] != own[k][:2]])
lag = {}
for k, r in M.items():
    if r["published_date"]:
        y, m = map(int, k.split("-"))
        end = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))
        lag[k] = (dt.date.fromisoformat(r["published_date"]) - end).days
qe = {k: v for k, v in lag.items() if int(k[5:]) % 3 == 0}
print("quarter-end months dated:", len(qe), "of", len([k for k in M if int(k[5:]) % 3 == 0]), min(qe), "to", max(qe), "days", min(qe.values()), "to", max(qe.values()))
print("  day 6 or later:", {k: v for k, v in qe.items() if v >= 6}, "missing:", [k for k in M if int(k[5:]) % 3 == 0 and k not in qe])
oth = {k: v for k, v in lag.items() if k not in qe}
print("other months dated:", len(oth), min(oth), "to", max(oth), "days", min(oth.values()), "to", max(oth.values()), "missing from Apr 2021:", [k for k in M if k >= "2021-04" and k not in lag])
sl = {}
for f, d, u, t in items("en_*news*"):
    if "Results of Operations" in t:
        sl[d.replace("/", "-")] = 1
res = [r["results_date"] for r in R.values()]
print("slides listed on a later day than the report:", [(d, [x for x in res if 0 < (dt.date.fromisoformat(d) - dt.date.fromisoformat(x)).days < 5]) for d in sorted(sl) if d not in res])
gap = {q: (dt.date.fromisoformat(r["results_date"]) - dt.date(int(q[:4]), {"1": 3, "2": 6, "3": 9, "4": 12}[q[-1]], 30)).days for q, r in R.items()}
print("results come", min(gap.values()), "to", max(gap.values()), "days after day 30 of the quarter's last month")
