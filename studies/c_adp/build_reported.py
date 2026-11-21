"""Build reported.csv (ADP's US pays per control growth, each fiscal quarter, as first
reported) and guidance.csv (ADP's fiscal-year pays per control outlook in each release)
from the 8-K exhibits downloaded by get_data.py.

Quarter value: the first number on the "Change in pays per control - U.S." row of the Key
Statistics table (the three months column), checked against the bullet "pays per control
increased X%" where both exist.
Guidance: the outlook sentence ("Increase in pays per control of 2% to 3%", "ADP still
expects pays per control to increase 2.5% for the year", "approximately flat", ...).
"""
import csv
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textutil import text_of  # noqa: E402

DATA = os.path.join(HERE, "data")
NUM = r"\(?-?\d+(?:\.\d+)?\)?"


def num(s):
    s = s.strip()
    neg = s.startswith("(") or s.startswith("-")
    v = float(s.strip("()-"))
    return -v if neg else v


def quarter_end(release):
    r = dt.date.fromisoformat(release)
    m = ((r.month - 1) // 3) * 3
    if m == 0:
        return dt.date(r.year - 1, 12, 31)
    return dt.date(r.year, m + 1, 1) - dt.timedelta(days=1)


def fiscal(qe):
    fy = qe.year + 1 if qe.month > 6 else qe.year
    fq = {9: 1, 12: 2, 3: 3, 6: 4}[qe.month]
    return fy, fq


def parse_release(text):
    flat = re.sub(r"\s+", " ", text)
    m = re.search(r"Change in pays per control - U\.S\.\s*(?:\([A-Za-z]\))?\s*(" + NUM + r")\s*%\s*(" + NUM + r")\s*%", flat)
    table = (num(m.group(1)), num(m.group(2))) if m else None
    b = re.search(r"pays per control (increased|decreased|was approximately flat)\s*(\d+(?:\.\d+)?)?\s*%?", flat, re.I)
    bullet = None
    if b:
        if "flat" in b.group(1).lower():
            bullet = ("approximately flat", 0.0)
        else:
            v = float(b.group(2))
            bullet = (b.group(0), -v if b.group(1).lower() == "decreased" else v)
    # guidance sentence
    g = None
    pat = re.compile(
        r"(?:(Increase|Decrease) in (?:U\.S\. )?pays per control (?:of )?"
        r"|pays per control (?:will |to )?(increase|decrease) "
        r"|increase in (?:U\.S\. )?pays per control of "
        r"|Pays per control - up "
        r"|U\.S\. pays per control of )"
        r"((?:about |approximately |~)?(?:flat|" + NUM + r"%?(?: to " + NUM + r"%?)?))", re.I)
    for mm in pat.finditer(flat):
        start = flat[max(0, mm.start() - 12):mm.start()].lower()
        g_txt = mm.group(0)
        word = (mm.group(1) or mm.group(2) or "").lower()
        if not word:
            word = "increase" if re.search(r"increase|up", g_txt, re.I) else ""
        val = mm.group(3)
        if "flat" in val.lower():
            lo = hi = 0.0
        else:
            nums = re.findall(NUM, val)
            vals = [num(x) for x in nums]
            if word == "decrease":
                vals = [-abs(x) for x in vals]
            lo, hi = min(vals), max(vals)
        ctx = flat[max(0, mm.start() - 60): mm.end() + 25]
        g = (lo, hi, ctx)
        break
    return table, bullet, g


def main():
    filings = json.load(open(os.path.join(DATA, "filings.json")))
    rows, guide, checks = [], [], []
    for fl in filings:
        if "2.02" not in fl["items"]:
            continue
        acc = fl["acc"].replace("-", "")
        best = None
        for d in fl["docs"]:
            p = os.path.join(DATA, "releases", f"{fl['date']}_{acc}_{d}")
            if not os.path.exists(p):
                continue
            t = text_of(p)
            if "pays per control" not in t.lower():
                continue
            table, bullet, g = parse_release(t)
            if table or g:
                best = (d, table, bullet, g)
                if table:
                    break
        if not best:
            print("no pays per control in", fl["date"])
            continue
        d, table, bullet, g = best
        qe = quarter_end(fl["date"])
        fy, fq = fiscal(qe)
        url = fl["base"] + d
        if table:
            if bullet and abs(bullet[1] - table[0]) > 1e-9 and fl["date"] >= "2018-10-01":
                checks.append(f"{fl['date']}: table {table[0]} vs bullet {bullet}")
            given = ("approximately flat" if bullet and "flat" in bullet[0] else f"{table[0]:g}%")
            dec = 1 if fl["date"] < "2020-10-01" else 0
            rows.append({"period_end": qe.isoformat(), "reported_value": table[0], "release_date": fl["date"],
                         "source_url": url,
                         "note": f"FY{fy} Q{fq}; as given: {given}; prior-year column {table[1]:g}%; "
                                 + ("one decimal" if dec else "whole percent")})
        if g:
            # the outlook in a fiscal Q4 release is for the next fiscal year
            gfy = fy + 1 if fq == 4 else fy
            guide.append({"release_date": fl["date"], "after_quarter": qe.isoformat(), "fiscal_year": gfy,
                          "low": g[0], "high": g[1], "mid": (g[0] + g[1]) / 2, "text": g[2], "source_url": url})
    # Sep 2013 quarter: only the prior-year column of the Sep 2014 release (needed for "same as a year ago")
    first = {r["period_end"] for r in rows}
    for r in list(rows):
        if r["period_end"] == "2014-09-30" and "2013-09-30" not in first:
            pv = float(re.search(r"prior-year column (-?[\d.]+)%", r["note"]).group(1))
            rows.append({"period_end": "2013-09-30", "reported_value": pv, "release_date": "",
                         "source_url": r["source_url"],
                         "note": "FY2014 Q1; prior-year column of the Oct 2014 release (as restated a year later; "
                                 "used only as a lag)"})
    rows.sort(key=lambda r: r["period_end"])
    with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(DATA, "guidance.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(guide[0].keys()))
        w.writeheader()
        w.writerows(guide)
    print(len(rows), "quarters", rows[0]["period_end"], rows[-1]["period_end"])
    print(len(guide), "guidance rows")
    for c in checks:
        print("CHECK", c)
    for r in rows:
        print(r["period_end"], r["release_date"], r["reported_value"], "|", r["note"])
    for g in guide:
        print(g["release_date"], "FY", g["fiscal_year"], g["low"], g["high"], "|", g["text"])


if __name__ == "__main__":
    main()
