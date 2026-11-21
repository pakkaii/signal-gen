"""Read Melco's quarterly earnings releases (6-K exhibit 99.1) and write reported.csv.

For each quarter it reads, from the paragraph text of that quarter's own release, the current
and year-ago operating revenue (called "net revenue" before 2018) of:
  City of Dreams (Macau), Studio City, Altira Macau, Mocha Clubs, and the group total.
The group total is read from the summary table of the release when the text only gives it
rounded to US$0.01 billion.

Each row of reported.csv is one (quarter, series) value from its own (first) release.
The year-ago values printed in the same release go to reported_yearago.csv, so growth can be
measured on the same accounting basis (Melco restated 2017 for the 2018 revenue standard).
"""
import csv
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textutil import to_text  # noqa: E402

DATA = os.path.join(HERE, "data")
SIXK = os.path.join(DATA, "6k")
QN = {"first": 1, "second": 2, "third": 3, "fourth": 4}
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}

PROPS = {
    "cod_macau": r"City of Dreams(?! Manila)(?: Macau)?",
    "studio_city": r"Studio City(?! Casino)",
    "altira": r"Altira(?: Macau)?",
    "mocha": r"Mocha(?: Clubs?)?(?: and Others?)?",
}
MONEY = r"US\$\s?([\d,]+(?:\.\d+)?)\s?(million|billion)"


def amount(num, unit):
    v = float(num.replace(",", ""))
    return v * 1000 if unit.lower() == "billion" else v


def flat(t):
    return re.sub(r"\s+", " ", t)


def find_prop(t, pat):
    """current and year-ago revenue for one property from its paragraph."""
    rev = r"(?:[Tt]otal operating revenues?|[Nn]et revenues?|[Oo]perating revenues?)"
    pats = [
        # "net revenue at City of Dreams was US$911.6 million compared to US$958.3 million"
        rf"{rev} (?:at|from|of) (?:the )?{pat}(?: (?:were|was|totaled|totalled|amounted to))? {MONEY}[^.$]{{0,120}}?(?:compared (?:to|with)|versus|from) {MONEY}",
        # "Net revenue from Mocha Clubs totaled US$38.5 million in the third quarter of 2014 as compared to US$38.6 million"
        rf"{rev} (?:at|from|of) (?:the )?{pat}[^.$]{{0,40}}?{MONEY}[^$]{{0,160}}?(?:compared (?:to|with)|versus|from) {MONEY}",
    ]
    for p in pats:
        m = re.search(p, t)
        if m:
            g = m.groups()
            return amount(g[0], g[1]), amount(g[2], g[3]), m.group(0)
    # "were US$88.2 million in the fourth quarters of both 2021 and 2020" / "in both the second quarters"
    m = re.search(rf"{rev} (?:at|from|of) (?:the )?{pat} (?:were|was) {MONEY} in (?:the \w+ quarters of both|both the \w+ quarters)", t)
    if m:
        v = amount(*m.groups())
        return v, v, m.group(0)
    # Studio City's first year (opened 27 October 2015): no year-ago figure, which was zero
    m = re.search(rf"{rev} (?:at|from|of) (?:the )?{pat} (?:were|was) {MONEY}\.", t)
    if m and pat == PROPS["studio_city"]:
        return amount(*m.groups()), 0.0, m.group(0) + " (opened 27 Oct 2015; year-ago 0)"
    return None


def find_group_table(t):
    """first row of the income statement: three months current, three months a year ago (US$ thousand)"""
    m = re.search(r"(?:Total operating revenues|Net revenues) \|[ |$]*([\d,]{5,})[ |$]*([\d,]{5,})", t)
    if m:
        return float(m.group(1).replace(",", "")) / 1000, float(m.group(2).replace(",", "")) / 1000, m.group(0)
    return None


def find_group(t, qword, year):
    rev = r"(?:[Tt]otal operating revenues?|[Nn]et revenues?)"
    p = rf"{rev} for the {qword} quarter of {year} (?:was|were) {MONEY}[^$]{{0,200}}?(?:from|compared (?:to|with)|versus) {MONEY}"
    m = re.search(p, t)
    if m:
        g = m.groups()
        return amount(g[0], g[1]), amount(g[2], g[3]), m.group(0)
    return None


def main():
    filings = json.load(open(os.path.join(DATA, "filings.json")))
    rows, yago, log = [], [], []
    seen = set()
    for fl in filings:
        acc = fl["acc"].replace("-", "")
        for n in fl["docs"]:
            path = os.path.join(SIXK, f"{fl['date']}_{acc}_{n}")
            if not os.path.exists(path) or os.path.getsize(path) < 20000:
                continue
            t = flat(to_text(path))
            head = t[:3000]
            m = re.search(r"(?i)(?:unaudited|announces?)[^.]{0,80}?(first|second|third|fourth) quarter (?:and full year )?(?:of |ended |20)", head)
            m2 = re.search(r"(?i)results for the (first|second|third|fourth) quarter(?: and (?:full )?year)?(?: ended \w+ \d+,)? (?:of )?(20\d\d)", head)
            mq = re.search(r"(?i)(first|second|third|fourth) quarter(?: and (?:full )?year)?(?: ended \w+ \d+,)? (?:of )?(20\d\d)", head)
            if not (m or m2) or not mq:
                continue
            qword, year = mq.group(1).lower(), int(mq.group(2))
            q = QN[qword]
            pe = f"{year}-{QEND[q]}"
            if pe in seen or pe < "2014-09-30":
                continue
            vals = {}
            g = find_group(t, qword, year)
            gt = find_group_table(t)
            if gt and (not g or (abs(gt[0] - g[0]) <= max(5.01, 0.006 * g[0]) and abs(gt[1] - g[1]) <= max(5.01, 0.006 * g[1]))):
                g = (gt[0], gt[1], "income statement table: " + gt[2])
            elif gt:
                print("group table disagrees with text", pe, gt[:2], g[:2])
            if g:
                vals["group"] = g
            dl = re.search(r"(?:MACAU|HONG KONG)[^,]{0,40}, (?:\w+day, )?(\w+\.? \d{1,2}, 20\d\d)", t[:4000])
            rel = fl["date"]
            if dl:
                ds = dl.group(1).replace(".", "").replace("Sept ", "Sep ")
                for fmt in ("%B %d, %Y", "%b %d, %Y"):
                    try:
                        rel = min(rel, datetime.datetime.strptime(ds, fmt).date().isoformat())
                        break
                    except ValueError:
                        pass
            for k, pat in PROPS.items():
                r = find_prop(t, pat)
                if r:
                    vals[k] = r
            if "cod_macau" not in vals:
                continue
            seen.add(pe)
            url = fl["base"] + n
            for k, (cur, prev, snip) in vals.items():
                rows.append({"period_end": pe, "reported_value": cur, "release_date": rel,
                             "source_url": url, "note": f"{k}, US$ million; 6-K filed {fl['date']}; {snip[:160]}"})
                yago.append({"period_end": pe, "series": k, "current": cur, "year_ago": prev,
                             "release_date": rel, "filed": fl["date"]})
            log.append((pe, rel, fl["date"], fl["accepted"][11:16], sorted(vals)))
    rows.sort(key=lambda r: (r["period_end"], r["note"]))
    with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(HERE, "reported_yearago.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "series", "current", "year_ago", "release_date", "filed"])
        w.writeheader()
        w.writerows(sorted(yago, key=lambda r: (r["period_end"], r["series"])))
    for x in sorted(log):
        print(*x)
    print("period_end, release date (press-release dateline or filing, whichever is earlier), 6-K filed, EDGAR accepted (UTC), series")
    print(len(log), "quarters")


if __name__ == "__main__":
    main()
