"""Read Landstar's earnings releases and write the reported truck figures.

reported.csv        total truck revenue per load ($), one row per fiscal quarter
reported_loads.csv  total truck loads, same layout
data/reported_detail.csv  everything: current and prior-year quarter as printed in the
                    same release, for total truck, BCO, and brokerage-and-other truck
                    (total minus BCO), plus the number of weeks in the quarter.

The quarter is the last two columns of the release's operating table
(13 or 14 weeks ended, current year then prior year). period_end is the calendar
quarter end nearest Landstar's fiscal quarter end (the last Saturday of the quarter).
"""
import calendar
import csv
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rows  # noqa: E402

DATA = os.path.join(HERE, "data")
REL = os.path.join(DATA, "releases")


def num(s):
    return float(s.replace(",", "").replace("$", "").replace("(", "-").replace(")", ""))


def quarter_end(release_date):
    y, m = int(release_date[:4]), int(release_date[5:7])
    for _ in range(4):
        m -= 1
        if m == 0:
            y, m = y - 1, 12
        if m in (3, 6, 9, 12):
            return f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]}"


def parse(path):
    sec, got = None, {}
    for label, nums in rows.table_rows(path):
        l = label.lower()
        if l.startswith("revenue generated through"):
            sec = "rev"
        elif l.startswith("number of loads"):
            sec = "loads"
        elif l.startswith("revenue per load"):
            sec = "rpl"
        elif l.startswith("revenue by capacity type") or l.startswith("truck capacity providers"):
            sec = None
        if sec is None or len(nums) < 2:
            continue
        if l.startswith("total truck transportation") and f"{sec}_total" not in got:
            got[f"{sec}_total"] = (num(nums[-2]), num(nums[-1]))
        elif "bco independent contractors" in l and f"{sec}_bco" not in got and sec in ("rev", "loads", "rpl"):
            got[f"{sec}_bco"] = (num(nums[-2]), num(nums[-1]))
    return got


def main():
    filings = json.load(open(os.path.join(DATA, "filings.json")))
    detail = []
    for fl in filings:
        if "2.02" not in fl["items"]:
            continue
        for name in fl["exhibits"]:
            path = os.path.join(REL, f"{fl['date']}_{name}")
            if not os.path.exists(path):
                print("missing file", fl["date"], name)
                continue
            g = parse(path)
            if not all(k in g for k in ("rev_total", "loads_total", "rpl_total")):
                continue
            txt = rows.text(path)
            # the Q4 release says e.g. "the 2016 fourth quarter included fourteen weeks of operations"
            pe = quarter_end(fl["date"])
            long_years = {int(y) for y in re.findall(
                r"(\d{4}) fourth quarter (?:ended [^.]{0,40}?)?included fourteen weeks", txt, re.I)}
            y = int(pe[:4])
            weeks = 14 if (pe.endswith("12-31") and y in long_years) else 13
            weeks_prior = 14 if (pe.endswith("12-31") and y - 1 in long_years) else 13
            r = {"period_end": pe, "release_date": fl["date"], "weeks": weeks, "weeks_prior": weeks_prior,
                 "source_url": fl["base"] + name}
            for k, (cur, prev) in g.items():
                r[k] = cur
                r[k + "_prior"] = prev
            # brokerage and other truck capacity = total truck minus BCO
            for s in ("", "_prior"):
                if "rev_bco" in g and "loads_bco" in g:
                    rv = r["rev_total" + s] - r["rev_bco" + s]
                    ld = r["loads_total" + s] - r["loads_bco" + s]
                    r["rev_brk" + s], r["loads_brk" + s] = rv, ld
                    r["rpl_brk" + s] = round(rv * 1000 / ld, 1)
            # check: revenue per load printed = revenue (thousands) / loads
            calc = r["rev_total"] * 1000 / r["loads_total"]
            if abs(calc - r["rpl_total"]) > 2:
                print("CHECK revenue per load", fl["date"], calc, r["rpl_total"])
            detail.append(r)
            print(fl["date"], pe, weeks, "wk", "rpl", r["rpl_total"], "loads", r["loads_total"],
                  "| prior", r["rpl_total_prior"], r["loads_total_prior"])
            break
    seen, out = set(), []
    for r in sorted(detail, key=lambda r: r["release_date"]):
        if r["period_end"] not in seen and r["period_end"] >= "2014-01-01":
            seen.add(r["period_end"])
            out.append(r)
    long_q = {r["period_end"] for r in out if r["weeks"] == 14}
    for r in out:  # a later release may not repeat that its prior-year quarter had 14 weeks
        if f"{int(r['period_end'][:4]) - 1}{r['period_end'][4:]}" in long_q:
            r["weeks_prior"] = 14
    keys = sorted({k for r in out for k in r},
                  key=lambda k: (k not in ("period_end", "release_date", "weeks", "weeks_prior"), k))
    with open(os.path.join(DATA, "reported_detail.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
    for fname, key, label in [("reported.csv", "rpl_total", "truck revenue per load, $"),
                              ("reported_loads.csv", "loads_total", "truck loads")]:
        with open(os.path.join(HERE, fname), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
            w.writeheader()
            for r in out:
                note = (f"{label}, total truck transportation, {r['weeks']}-week fiscal quarter; "
                        f"prior-year quarter in same release {r[key + '_prior']:.0f}")
                w.writerow({"period_end": r["period_end"], "reported_value": int(r[key]),
                            "release_date": r["release_date"], "source_url": r["source_url"], "note": note})
    print("quarters", len(out), out[0]["period_end"], out[-1]["period_end"])


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    main()
