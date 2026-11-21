"""Read Robert Half's earnings releases (8-K exhibit 99.1) and write the contract staffing figure.

The line used, by period (one consistent series: revenue from contract/temporary staff, after
removing revenue billed to Protiviti, Robert Half's own consulting arm):
  2014-2019 releases: "Temporary and consultant staffing" = Accountemps + OfficeTeam +
                      Robert Half Technology + Robert Half Management Resources
                      (Robert Half Finance & Accounting was permanent placement).
  2020-2021 releases: row "Temporary and consultant staffing" (divisions shown gross, less
                      "Elimination of intersegment revenues"). The Q3 2020 release restates Q3 2019
                      at 1,118,461, exactly the 2019 four-division sum, so the series is unchanged.
  2022 on:            row "Total contract talent solutions" (same definition, renamed).
Protiviti and permanent placement are excluded throughout.

reported.csv: one row per quarter, reported_value = contract revenue in $ thousands.
data/reported_detail.csv: the level, the prior-year level printed in the same release, and
  year-on-year growth as reported and "as adjusted" (same billing days, constant currency),
  globally and for the United States, as printed in the release's growth table.
data/growth_vintages.csv: every quarter's growth as printed in each release (each release
  repeats six quarters), to check restatements.
"""
import calendar
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rows  # noqa: E402

DATA = os.path.join(HERE, "data")
REL = os.path.join(DATA, "releases")
TEMP_DIVS = ("accountemps", "officeteam", "robert half technology", "robert half management resources")
CTS_LABELS = ("temporary and consultant staffing", "total contract talent solutions",
              "contract talent solutions")


def num(s):
    return float(s.replace(",", "").replace("$", "").replace("(", "-").replace(")", "").replace("%", ""))


def quarter_end(release_date):
    y, m = int(release_date[:4]), int(release_date[5:7])
    for _ in range(4):
        m -= 1
        if m == 0:
            y, m = y - 1, 12
        if m in (3, 6, 9, 12):
            return f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]}"


def prev_quarters(pe, n):
    """The n quarter ends up to and including pe, oldest first."""
    y, m = int(pe[:4]), int(pe[5:7])
    out = []
    for _ in range(n):
        out.append(f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]}")
        m -= 3
        if m <= 0:
            y, m = y - 1, m + 12
    return out[::-1]


def levels(rws):
    """Contract revenue for the quarter and the prior-year quarter, from the first revenue table."""
    start = None
    for i, (l, n) in enumerate(rws):
        if not n and re.match(r"(service )?revenues( information)?:?$", l.strip().lower()):
            start = i
            break
    if start is None:
        return None
    divs, cts, total = {}, None, None
    for l, n in rws[start + 1:start + 16]:
        ll = l.lower().strip().replace("roberth half", "robert half")  # typo in the Q2 2020 release
        if ll in ("contract talent solutions",) and not n:
            continue  # heading only
        if not n:
            continue
        if ll in TEMP_DIVS or ll in ("finance and accounting", "administrative and customer support", "technology"):
            divs[ll] = n
        elif ll in CTS_LABELS and cts is None:
            cts = n
        if ll.startswith("total") and "talent" not in ll:
            total = n
            break

    def pick(nums):
        v = [num(x) for x in nums]
        if len(v) > 8:  # multi-quarter restatement table, oldest first: current last, year-ago 4 before
            return v[-1], v[-5]
        if len(v) >= 4 and all(abs(x) < 101 for x in v[1::2]):  # value, %, value, % layout
            return v[0], v[2]
        return v[0], v[1]

    # current-quarter practice mix (gross of intersegment): finance & accounting, admin, technology
    c = {k: pick(v)[0] for k, v in divs.items()}
    if "finance and accounting" in c:
        mix = (c["finance and accounting"], c.get("administrative and customer support"), c.get("technology"))
    elif all(d in c for d in TEMP_DIVS):
        mix = (c["accountemps"] + c["robert half management resources"], c["officeteam"], c["robert half technology"])
    else:
        mix = (None, None, None)
    if cts is not None:
        return pick(cts) + mix
    if all(d in divs for d in TEMP_DIVS):
        cur = sum(pick(divs[d])[0] for d in TEMP_DIVS)
        pri = sum(pick(divs[d])[1] for d in TEMP_DIVS)
        return (cur, pri) + mix
    return None


def total_revenue(rws):
    for l, n in rws:
        if re.match(r"(net )?service revenues$", l.strip().lower()) and len(n) >= 2:
            return num(n[0]), num(n[1])
    return None, None


def growth(rws, pe):
    """Six quarters of growth for global and US contract staffing, as reported and as adjusted."""
    out = {}
    start = None
    for i, (l, n) in enumerate(rws):
        if l.startswith("Year-Over-Year Growth Rates (As Reported)"):
            start = i
            break
    if start is None:
        return out
    region = "global"
    qs = prev_quarters(pe, 6)
    for l, n in rws[start + 1:start + 40]:
        ll = l.lower().strip()
        if ll == "global":
            region = "global"
        elif ll == "united states":
            region = "us"
        elif ll == "international":
            break
        elif ll in CTS_LABELS and len(n) == 12 and region not in out:
            v = [num(x) for x in n]
            out[region] = {q: (v[k], v[k + 6]) for k, q in enumerate(qs)}
    return out


def main():
    filings = json.load(open(os.path.join(DATA, "filings.json")))
    detail, vint = [], []
    for fl in filings:
        if "2.02" not in fl["items"]:
            continue
        for name in fl["exhibits"]:
            path = os.path.join(REL, f"{fl['date']}_{name}")
            rws = rows.table_rows(path)
            pe = quarter_end(fl["date"])
            lv = levels(rws)
            g = growth(rws, pe)
            if lv is None or "global" not in g:
                print("could not parse", fl["date"], name, lv, list(g))
                continue
            cur, pri, m_fa, m_adm, m_tech = lv
            tot, tot_pri = total_revenue(rws)
            r = {"period_end": pe, "release_date": fl["date"], "source_url": fl["base"] + name,
                 "cts": cur, "cts_prior": pri, "total": tot, "total_prior": tot_pri,
                 "mix_fa": m_fa, "mix_admin": m_adm, "mix_tech": m_tech,
                 "g_calc": round(100 * (cur / pri - 1), 2),
                 "g_rep": g["global"][pe][0], "g_adj": g["global"][pe][1],
                 "us_rep": g.get("us", {}).get(pe, (None, None))[0],
                 "us_adj": g.get("us", {}).get(pe, (None, None))[1]}
            if abs(r["g_calc"] - r["g_rep"]) > 0.15:
                print("CHECK growth", pe, r["g_calc"], r["g_rep"])
            detail.append(r)
            for region, d in g.items():
                for q, (rep, adj) in d.items():
                    vint.append({"release_date": fl["date"], "region": region, "quarter": q,
                                 "g_rep": rep, "g_adj": adj})
            break
    detail.sort(key=lambda r: r["period_end"])
    with open(os.path.join(DATA, "reported_detail.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(detail[0].keys()))
        w.writeheader()
        w.writerows(detail)
    with open(os.path.join(DATA, "growth_vintages.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(vint[0].keys()))
        w.writeheader()
        w.writerows(vint)
    with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
        w.writeheader()
        for r in detail:
            yr = int(r["release_date"][:4])
            line = ("Accountemps+OfficeTeam+RH Technology+RH Management Resources (temporary and consultant staffing)"
                    if yr <= 2019 else "Temporary and consultant staffing" if yr <= 2021
                    else "Total contract talent solutions")
            w.writerow({"period_end": r["period_end"], "reported_value": int(r["cts"]),
                        "release_date": r["release_date"], "source_url": r["source_url"],
                        "note": (f"$ thousands; line: {line}; prior-year quarter in same release {r['cts_prior']:.0f}; "
                                 f"YoY {r['g_rep']}% as reported, {r['g_adj']}% as adjusted; "
                                 f"US {r['us_rep']}% / {r['us_adj']}%")})
    for r in detail:
        print(r["period_end"], r["release_date"], int(r["cts"]), r["g_calc"], r["g_rep"], r["g_adj"], r["us_rep"], r["us_adj"])
    print("quarters", len(detail))
    # restatements: same quarter, different releases
    by = {}
    for v in vint:
        if v["region"] == "global":
            by.setdefault(v["quarter"], set()).add((v["g_rep"], v["g_adj"]))
    diff = {q: s for q, s in by.items() if len(s) > 1}
    print("quarters whose printed global growth differs between releases:", len(diff))
    for q in sorted(diff):
        print("  ", q, sorted(diff[q]))


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    main()
