"""Builds panel.csv: quarterly total revenue and its year-on-year growth for every chain,
from the SEC XBRL "companyfacts" files saved by get_data.py (one uniform source).

Run:  .venv/Scripts/python -I studies/f_store_chains/build_panel.py

How each number is made
  revenue      the largest untagged-by-segment revenue figure for the period among the standard
               tags (Revenues, RevenueFromContractWithCustomer..., SalesRevenueNet, ...), as
               first filed in a 10-Q or 10-K. The fourth quarter is the annual figure minus the
               first three quarters.
  growth       this quarter against the same quarter a year earlier AS RESTATED IN THE SAME
               FILING (so a sold business or a changed accounting rule does not create a false
               jump). For the fourth quarter the year-ago figure is last year's annual figure
               from this year's 10-K minus the year-ago quarters shown in this year's 10-Qs.
  53 weeks     where the two quarters differ in length by five days or more (a 53-week fiscal
               year adds a week to one quarter), growth is of revenue per day, and the row is noted.
  release_date the first 8-K with item 2.02 ("results of operations") filed after the quarter
               ended and no later than the 10-Q or 10-K; if there is none, the 10-Q/10-K date.
               This counts a preliminary sales announcement (common in January) as the release.
"""
import csv
import json
import pathlib
import sys
from collections import defaultdict
from datetime import date, timedelta

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from companies import COMPANIES   # noqa: E402

SEC = HERE / "data" / "sec"
TAGS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
        "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet", "SalesRevenueGoodsNet",
        "RevenuesNetOfInterestExpense", "SalesRevenueServicesNet", "FoodAndBeverageRevenue"]
FORMS = ("10-Q", "10-K", "10-KT")
FIRST = "2013-01-01"


def d(s):
    return date.fromisoformat(s)


def load_facts(t):
    """{(start, end): {accession: (value, filed, form)}}, the largest value among the revenue tags."""
    j = json.loads((SEC / f"{t}_facts.json").read_text())
    us = j["facts"].get("us-gaap", {})
    out = defaultdict(dict)
    for tag in TAGS:
        for f in us.get(tag, {}).get("units", {}).get("USD", []):
            if f.get("form") not in FORMS or "start" not in f:
                continue
            k = (f["start"], f["end"])
            old = out[k].get(f["accn"])
            if old is None or f["val"] > old[0]:
                out[k][f["accn"]] = (f["val"], f["filed"], f["form"])
    return out, int(j["cik"])


def first_filed(byacc):
    acc = min(byacc, key=lambda a: (byacc[a][1], a))
    return acc, byacc[acc]


def near(facts, acc, start, end, tol=12):
    """The fact in filing `acc` whose period is about (start, end): returns (value, start, end) or None."""
    best = None
    for (s, e), byacc in facts.items():
        if acc in byacc and abs((d(s) - start).days) <= tol and abs((d(e) - end).days) <= tol:
            gap = abs((d(s) - start).days) + abs((d(e) - end).days)
            if best is None or gap < best[0]:
                best = (gap, byacc[acc][0], s, e)
    return best[1:] if best else None


def build(t):
    facts, cik = load_facts(t)
    dur = {k: (d(k[1]) - d(k[0])).days + 1 for k in facts}
    quarters = {}                                    # end -> dict
    for k in facts:
        if 75 <= dur[k] <= 125:
            acc, (val, filed, form) = first_filed(facts[k])
            old = quarters.get(k[1])
            if old is None or filed < old["filed"]:
                quarters[k[1]] = {"start": k[0], "end": k[1], "days": dur[k], "val": val, "acc": acc, "filed": filed,
                                  "form": form, "how": "quarter as filed"}
    # year-ago comparative from the same filing
    for q in quarters.values():
        pr = near(facts, q["acc"], d(q["start"]) - timedelta(days=364), d(q["end"]) - timedelta(days=364))
        if pr and 75 <= (d(pr[2]) - d(pr[1])).days + 1 <= 125:
            q["prior"], q["prior_days"] = pr[0], (d(pr[2]) - d(pr[1])).days + 1
    # a quarter first tagged as a comparative a year later is not an as-first-filed figure: keep only
    # quarters whose first filing came within 120 days of the quarter end
    quarters = {e: q for e, q in quarters.items() if (d(q["filed"]) - d(e)).days <= 120}
    # fourth quarters from annual figures
    for k in sorted(facts):
        if not 350 <= dur[k] <= 380:
            continue
        acc, (val, filed, form) = first_filed(facts[k])
        if (d(filed) - d(k[1])).days > 150 or k[1] in quarters:
            continue
        inside = sorted((q for q in quarters.values() if k[0] <= q["start"] and q["end"] < k[1]), key=lambda q: q["end"])
        if len(inside) != 3 or abs((d(inside[0]["start"]) - d(k[0])).days) > 7:
            continue
        q4 = {"start": (d(inside[-1]["end"]) + timedelta(days=1)).isoformat(), "end": k[1], "acc": acc, "filed": filed,
              "form": form, "val": val - sum(q["val"] for q in inside), "how": "annual minus three quarters"}
        q4["days"] = (d(q4["end"]) - d(q4["start"])).days + 1
        pa = near(facts, acc, d(k[0]) - timedelta(days=364), d(k[1]) - timedelta(days=364))
        if pa and all("prior" in q for q in inside):
            q4["prior"] = pa[0] - sum(q["prior"] for q in inside)
            q4["prior_days"] = (d(pa[2]) - d(pa[1])).days + 1 - sum(q["prior_days"] for q in inside)
        quarters[k[1]] = q4
    # release dates
    fil = list(csv.DictReader(open(SEC / f"{t}_filings.csv")))
    rel = sorted(f["filing_date"] for f in fil if f["form"] == "8-K" and "2.02" in f["items"])
    rows = []
    name, _, _, _, _, _, first_period = COMPANIES[t]
    for e in sorted(quarters):
        q = quarters[e]
        if e < (first_period or FIRST) or q["val"] <= 0:
            continue
        note = []
        limit = (d(q["filed"]) + timedelta(days=3)).isoformat()
        cand = [r for r in rel if e < r <= limit]
        if cand:
            release = cand[0]
        else:
            release = q["filed"]
            note.append("no item 2.02 8-K found: release date is the 10-Q/10-K date")
        yoy = ""
        if q.get("prior") and q["prior"] > 0:
            if abs(q["days"] - q["prior_days"]) >= 5:
                yoy = (q["val"] / q["days"]) / (q["prior"] / q["prior_days"]) - 1
                note.append(f"53-week effect: {q['days']} days against {q['prior_days']} a year earlier; growth is per day")
            else:
                yoy = q["val"] / q["prior"] - 1
            yoy = round(100 * yoy, 3)
        else:
            note.append("no year-ago figure in the same filing")
        rows.append({"company": t, "name": name, "period_start": q["start"], "period_end": e, "days": q["days"],
                     "revenue_usd_m": round(q["val"] / 1e6, 3),
                     "year_ago_revenue_usd_m": round(q["prior"] / 1e6, 3) if q.get("prior") else "",
                     "yoy_growth_pct": yoy, "release_date": release, "filing_date": q["filed"], "how": q["how"],
                     "source": f"https://www.sec.gov/Archives/edgar/data/{cik}/{q['acc'].replace('-', '')}/ (XBRL companyfacts, {q['form']})",
                     "note": "; ".join(note)})
    return rows


def main():
    allrows = []
    for t in COMPANIES:
        if not (SEC / f"{t}_facts.json").exists():
            print(t, "no facts file")
            continue
        rows = build(t)
        allrows += rows
        g = [r for r in rows if r["yoy_growth_pct"] != ""]
        gaps = sum(1 for a, b in zip(rows, rows[1:]) if not 75 <= (d(b["period_end"]) - d(a["period_end"])).days <= 125)
        lead = sorted((d(r["release_date"]) - d(r["period_end"])).days for r in rows)
        print(f"{t:5s} quarters {len(rows):3d} ({rows[0]['period_end'] if rows else ''}..{rows[-1]['period_end'] if rows else ''}) "
              f"with growth {len(g):3d}, gaps {gaps}, 53-week rows {sum('53-week' in r['note'] for r in rows)}, "
              f"no 2.02 {sum('2.02' in r['note'] for r in rows)}, median days to release {lead[len(lead) // 2] if lead else ''}, "
              f"min {lead[0] if lead else ''}")
    with open(HERE / "panel.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(allrows[0]))
        w.writeheader()
        w.writerows(allrows)
    print(len(allrows), "rows ->", HERE / "panel.csv")


if __name__ == "__main__":
    main()
