"""Read the downloaded earnings releases and write the reported figures.

D.R. Horton -> reported.csv: net sales orders (homes) for each fiscal quarter,
plus the prior-year quarter as printed in the same release (in the note).
Lennar -> data/lennar_orders.csv: new orders (homes) for each fiscal quarter,
with its release date, plus the prior-year figure printed in the same release.
"""
import calendar
import csv
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
REL = os.path.join(DATA, "releases")
MONTHS = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july",
                                           "august", "september", "october", "november", "december"])}
MDAY = {2: 28, 5: 31, 8: 31, 11: 30, 3: 31, 6: 30, 9: 30, 12: 31}
NUM = r"(\d{1,3}(?:,\d{3})+|\d{3,6})"


def flat(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    t = re.sub(r"(?i)</(tr|p|div)>|<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", " | ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ").replace("‑", "-").replace("’", "'")
    t = re.sub(r"\s+", " ", t)
    return re.sub(r"(\| ?)+", "| ", t)


def n(s):
    return int(s.replace(",", ""))


def period(month, year):
    m = MONTHS[month.lower()]
    return f"{int(year)}-{m:02d}-{MDAY[m]}"


def last_quarter_end(release_date, months):
    """Latest fiscal quarter end (month in `months`) strictly before the release date."""
    y, m = int(release_date[:4]), int(release_date[5:7])
    for _ in range(4):
        m -= 1
        if m == 0:
            y, m = y - 1, 12
        if m in months:
            return f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]}"


# 2014-2025: 'Net sales orders for the third quarter ended June 30, 2025 totaled 23,071 homes'
DHI_PAT = re.compile(r"Net sales orders for the (?:first|second|third|fourth) quarter ended (\w+) \d{1,2}, (\d{4})"
                     r" [^.$]{0,40}?(?:to|totaled|of|were) " + NUM + r" homes", re.I)
# from Oct 2025: 'Net sales orders increased 5% to 20,078 homes' (first one is the quarter)
DHI_PAT2 = re.compile(r"Net sales orders (?:increased|decreased|were flat|totaled|of)[^.$]{0,25}?(?:to |at )?"
                      + NUM + r" homes", re.I)
LEN_PAT = re.compile(r"New orders (?:of|increased|decreased|were|totaled|rose|declined)[^$|]{0,45}?" + NUM +
                     r" homes|Lennar had " + NUM + r" new orders", re.I)  # 2nd form: 14 Sep 2017 early release


def dhi():
    rows = []
    for fl in json.load(open(os.path.join(DATA, "filings_dhi.json"))):
        for name in fl["exhibits"]:
            t = flat(os.path.join(REL, f"dhi_{fl['date']}_{name}"))
            pe = last_quarter_end(fl["date"], (3, 6, 9, 12))
            m = DHI_PAT.search(t)
            if m:
                if period(m.group(1), m.group(2)) != pe:
                    print("DHI period mismatch", fl["date"], m.group(0))
                    continue
                cur = n(m.group(3))
            else:
                m = DHI_PAT2.search(t)
                if not m:
                    print("DHI no match", fl["date"], name)
                    continue
                cur = n(m.group(1))
            print("DHI", fl["date"], pe, cur, "|", m.group(0)[:110])
            rows.append({"period_end": pe, "reported_value": cur, "release_date": fl["date"],
                         "source_url": fl["base"] + name,
                         "note": "net sales orders, homes, three months"})
    out, seen = [], set()
    for r in sorted(rows, key=lambda r: r["release_date"]):
        if r["period_end"] not in seen:
            seen.add(r["period_end"])
            out.append(r)
    with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
        w.writeheader()
        w.writerows(out)
    print("DHI quarters", len(out))


def lennar():
    rows = []
    for fl in json.load(open(os.path.join(DATA, "filings_len.json"))):
        for name in fl["exhibits"]:
            t = flat(os.path.join(REL, f"len_{fl['date']}_{name}"))
            m = LEN_PAT.search(t)
            if not m or "ex992" in name:
                print("LEN no match", fl["date"], name)
                continue
            pe = last_quarter_end(fl["date"], (2, 5, 8, 11))
            val = n(m.group(1) or m.group(2))
            print("LEN", fl["date"], pe, val, "|", m.group(0)[:100])
            rows.append({"period_end": pe, "orders": val,
                         "release_date": fl["date"], "source_url": fl["base"] + name})
    out, seen = [], set()
    for r in sorted(rows, key=lambda r: r["release_date"]):
        if r["period_end"] not in seen:
            seen.add(r["period_end"])
            out.append(r)
    with open(os.path.join(DATA, "lennar_orders.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("Lennar quarters", len(out))


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    dhi()
    lennar()
