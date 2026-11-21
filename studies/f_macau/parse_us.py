"""Read Wynn Resorts and MGM Resorts earnings releases (8-K exhibit 99.1) for the revenue
of their Macau properties. Writes wynn_reported.csv and mgm_reported.csv
(period_end, value, year_ago, release_date, source_url, note). US$ million.

Wynn: operating (before 2018 "net") revenues of Wynn Macau plus Wynn Palace, each with
      the year-ago figure stated in the same sentence.
MGM:  MGM China net revenues, with the year-ago figure from the same release.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textutil import to_text

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
QN = {"first": 1, "second": 2, "third": 3, "fourth": 4}
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
NUM = r"\$\s?([\d,]+(?:\.\d+)?)\s*(million|billion)"


def val(n, unit):
    v = float(n.replace(",", ""))
    return round(v * 1000, 1) if unit.lower() == "billion" else v


def releases(tag):
    d = os.path.join(HERE, "data", "8k_" + tag)
    for f in json.load(open(os.path.join(d, "filings.json"))):
        acc = f["acc"].replace("-", "")
        best = None
        for n in f.get("docs", []):
            p = os.path.join(d, f"{f['date']}_{acc}_{n}")
            if os.path.exists(p) and re.search(r"99|press|pr", n.lower()):
                if best is None or os.path.getsize(p) > os.path.getsize(best[0]):
                    best = (p, f["base"] + n)
        if best:
            yield f["date"], best[1], re.sub(r"\s+", " ", to_text(best[0]))


def wynn():
    rows = {}
    for date, url, t in releases("wynn"):
        found = {}
        for m in re.finditer(r"(?:Operating|Net) revenues from (Wynn Palace|Wynn Macau|our Macau Operations) were "
                             + NUM + r" for the (first|second|third|fourth) quarter of (\d{4})\s?,.{0,90}?(?:from|compared to|compared with|in line with) " + NUM, t):
            prop = m.group(1).replace("our ", "")
            if prop not in found:
                found[prop] = (val(m.group(2), m.group(3)), val(m.group(6), m.group(7)), QN[m.group(4)], int(m.group(5)), m.group(0)[:160])
        # Wynn Palace's first four quarters (opened 22 Aug 2016): no year-ago figure is given
        m = re.search(r"Net revenues and Adjusted Property EBITDA from Wynn Palace were " + NUM + r" and .{0,40}?respectively, for the "
                      r"(first|second|third|fourth) quarter of (\d{4})", t)
        if m and "Wynn Palace" not in found:
            found["Wynn Palace"] = (val(m.group(1), m.group(2)), 0.0, QN[m.group(3)], int(m.group(4)), m.group(0)[:160])
        if not found:
            # 2014 to early 2016 wording
            m = re.search(r"Macau Operations In the (first|second|third|fourth) quarter of (\d{4})\s?, net revenues were " + NUM +
                          r".{0,60}?from the " + NUM, t)
            if m:
                found["Macau Operations"] = (val(m.group(3), m.group(4)), val(m.group(5), m.group(6)), QN[m.group(1)], int(m.group(2)), m.group(0)[:160])
        if not found:
            print("wynn: nothing read in", date, url)
            continue
        q, y = next(iter(found.values()))[2:4]
        cur = sum(v[0] for v in found.values())
        ya = sum(v[1] for v in found.values())
        pe = f"{y}-{QEND[q]}"
        if pe not in rows:
            rows[pe] = [pe, round(cur, 1), round(ya, 1), date, url, "wynn_macau_ops: " + " + ".join(sorted(found)) + "; " + " / ".join(v[4] for v in found.values())]
    return rows


def mgm():
    """First table row 'MGM China | current | year-ago' in each release is segment net
    revenues in US$ thousand (the later one is Adjusted Property EBITDA). The quarter is the
    last quarter-end before the filing date; the earliest filing for a quarter wins."""
    import datetime as dt
    rows = {}
    for date, url, t in releases("mgm"):
        m = re.search(r"MGM China \|[ |$]*([\d,]{6,})[ |$]*([\d,]{5,}) ", t)
        if not m:
            print("mgm: no MGM China row in", date, url)
            continue
        d = dt.date.fromisoformat(date)
        q = (d.month - 1) // 3  # quarters completed this year
        y, q = (d.year - 1, 4) if q == 0 else (d.year, q)
        pe = f"{y}-{QEND[q]}"
        cur, ya = (float(x.replace(",", "")) / 1000 for x in m.groups())
        if pe not in rows:
            rows[pe] = [pe, round(cur, 1), round(ya, 1), date, url, "mgm_china net revenues; table row: " + m.group(0)[:80]]
    return rows


def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period_end", "value", "year_ago", "release_date", "source_url", "note"])
        for k in sorted(rows):
            w.writerow(rows[k])


if __name__ == "__main__":
    for name, fn in (("wynn", wynn), ("mgm", mgm)):
        r = fn()
        write(name + "_reported.csv", r)
        ks = sorted(r)
        for k in ks:
            prev = f"{int(k[:4]) - 1}{k[4:]}"
            chk = "" if prev not in r else ("same" if abs(r[prev][1] - r[k][2]) < 0.6 else f"year-ago restated from {r[prev][1]}")
            print(name, k, r[k][1], r[k][2], r[k][3], chk)
