"""Read the downloaded Builders FirstSource earnings releases and write reported.csv.

For each quarterly release: GAAP net sales for the three months (current and
prior year, both as printed in that same release, in USD millions), plus the
company's own split of the year-on-year change into core organic growth,
acquisitions and commodity (lumber) price effects, where the release gives it.
The split goes to data/sales_split.csv.
"""
import csv
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
REL = os.path.join(DATA, "releases")


def flat(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    t = re.sub(r"(?i)</(tr|p|div)>|<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", " | ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ").replace("​", "")
    t = re.sub(r"\s+", " ", t)
    return re.sub(r"(\| ?)+", "| ", t)


def quarter_of(release_date):
    y, m = int(release_date[:4]), int(release_date[5:7])
    if m <= 3:
        return y - 1, 4
    return y, (m - 1) // 3


NUM = r"\(?\d[\d,]*\.?\d*"
ROW = re.compile(rf"(?:Net s|(?<![A-Za-z] )S)ales \| (?:\$ \| )?({NUM}) \| (?:\$ \| )?({NUM})")


def to_millions(s):
    v = float(s.replace(",", ""))
    return v / 1000 if v > 50000 else v


def gaap_quarter_sales(t, y):
    """First 'Net sales' (or 'Sales') row under a three-month header for year y,
    preferring the GAAP statement of operations over the adjusted schedules."""
    for need_statement in (True, False):
        r = _find_row(t, y, need_statement)
        if r:
            return r
    return _q4_fallback(t, y)


def _q4_fallback(t, y):
    """Q4 2015 and Q4 2016 releases print the quarter only in the pro forma schedules.
    Their first 'Net sales' row (before acquisitions are added back) is the GAAP figure."""
    # Q4 2015 release: separate 'Fourth Quarter 2015' and 'Fourth Quarter 2014' schedules, BLDR column first
    cur = re.search(rf"Fourth Quarter {y} \| (?:Historical \| )?Builders FirstSource[^$]{{0,300}}?Net sales \| \$ \| ({NUM})", t)
    pri = re.search(rf"Fourth Quarter {y - 1} \| (?:Historical \| )?Builders FirstSource[^$]{{0,300}}?Net sales \| \$ \| ({NUM})", t)
    if cur and pri:
        return to_millions(cur.group(1)), to_millions(pri.group(1)), True
    # Q4 2016 release: three-month column, then 'Sales attributable to acquisitions' added below
    m = re.search(rf"Three months ended December 31, \| Twelve months ended December 31, \| {y} \| {y - 1} \(1\) \|"
                  rf"[^$]{{0,120}}?Net sales \| \$ \| ({NUM}) \| \$ \| ({NUM})", t)
    if m:
        return to_millions(m.group(1)), to_millions(m.group(2)), True
    return None


def _find_row(t, y, need_statement):
    for m in ROW.finditer(t):
        if need_statement and not re.search(r"statements? of operations", t[max(0, m.start() - 600):m.start()], re.I):
            continue
        ctx = t[max(0, m.start() - 600):m.start()]
        periods = list(re.finditer(r"(three|six|nine|twelve) months ended|years? ended", ctx, re.I))
        if not periods:
            continue
        first = periods[0]  # the table's first column group is the leftmost header
        if not first.group(0).lower().startswith("three"):
            continue
        # table title (just before the header) and the header block itself
        window = ctx[max(0, first.start() - 200):]
        if re.search(r"pro forma|probuild|combined", window, re.I):
            continue
        yrs = re.findall(r"\b(20\d\d)\b", ctx[first.start():])
        if not yrs or yrs[0] != str(y):
            continue
        adjusted = bool(re.search(r"adjusted|financial data", window, re.I))
        return to_millions(m.group(1)), to_millions(m.group(2)), adjusted
    return None


def pct(t, pattern):
    m = re.search(pattern, t, re.I)
    return float(m.group(1)) if m else None


def split(t):
    """Company's own decomposition of the year-on-year change, in percentage points."""
    P = r"(\d+\.?\d*)\s?%"
    NEG = re.compile(r"declin|decreas|lower|down|deflation", re.I)
    pats = {
        "core_organic": [
            rf"core organic (?:net )?sales(?:, which excludes[^.]*?periods,)? (?:increased|grew|declined|decreased|were lower|were down|were up)(?: by)? {P}",
            rf"(?:decline|decrease|increase|growth) in core organic (?:net )?sales of {P}",
            rf"{P} (?:decline|decrease|increase) in core organic",
            rf"core organic growth (?:increased by|of) {P}",
        ],
        "commodity": [
            rf"commodity (?:price )?(?:inflation|deflation)(?: added| contributed| increased net sales(?: by)?| decreased (?:net )?sales by| reduced (?:net )?sales by| of| was) {P}",
        ],
        "acquisitions": [
            rf"acquisitions(?:, excluding the BMC merger,| completed (?:during|within) the (?:prior|last) [a-z]+ (?:quarters|months)(?:, excluding the BMC merger)?,?)? contributed(?: to)?(?: net sales growth of| growth of| net sales growth)? {P}",
            rf"acquisitions contributing {P}",
            rf"growth from acquisitions of {P}",
            rf"offset by acquisitions of {P}",
        ],
    }
    # Only use text under a quarter heading, not under a full-year or year-to-date heading.
    heads = [(m.start(), bool(m.group(1))) for m in re.finditer(
        r"((?:First|Second|Third|Fourth) Quarter 20\d\d)|Full[ -]Year|Year to Date|Fiscal 20\d\d|Twelve Months|First Half", t)]

    def in_quarter_section(pos):
        prev = [q for p, q in heads if p < pos]
        return not prev or prev[-1]

    s = {}
    for key, plist in pats.items():
        best = None
        for p in plist:
            for m in re.finditer(p, t, re.I):
                if in_quarter_section(m.start()):
                    if best is None or m.start() < best.start():
                        best = m
                    break
        if best:
            v = float(best.group(1))
            sign_text = best.group(0) if key != "acquisitions" else ""
            s[key] = -v if NEG.search(sign_text) else v
    if "core_organic" not in s:
        m = re.search(r"core organic (?:net )?sales were flat", t, re.I)
        if m and in_quarter_section(m.start()):
            s["core_organic"] = 0.0
    return s


def main():
    filings = json.load(open(os.path.join(DATA, "filings.json")))
    rows, splits = [], []
    for fl in filings:
        y, q = quarter_of(fl["date"])
        for n in fl["exhibits"]:
            if "ex99_2" in n:
                continue
            t = flat(os.path.join(REL, f"{fl['date']}_{n}"))
            qname = ["March 31", "June 30", "September 30", "December 31"][q - 1]
            if not re.search(rf"(?:three months|quarter) ended {qname}, {y}|{['first', 'second', 'third', 'fourth'][q - 1]} quarter (?:of )?(?:fiscal )?{y}", t, re.I):
                print(fl["date"], n, "no quarterly results for", y, q)
                continue
            r = gaap_quarter_sales(t, y)
            hp = pct(t, r"net sales[^.]{0,120}?(?:an? )?(?:increase|decrease|growth|decline)(?: of)? (?:of )?(\d+\.?\d*)\s?(?:%|percent)")
            sp = split(t)
            print(fl["date"], n, f"{y}Q{q}", r, "headline %:", hp, sp)
            if r:
                rows.append({"period_end": f"{y}-{q * 3:02d}-{qname.split()[1]}", "reported_value": round(r[0], 1),
                             "release_date": fl["date"], "source_url": fl["base"] + n,
                             "note": f"GAAP net sales, three months, USD millions; "
                                     f"prior-year value in same release: {round(r[1], 1)}"})
                splits.append({"period_end": rows[-1]["period_end"], "release_date": fl["date"], **sp})
    seen, out = set(), []
    for r in sorted(rows, key=lambda r: r["release_date"]):
        if r["period_end"] not in seen:
            seen.add(r["period_end"])
            out.append(r)
    with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
        w.writeheader()
        w.writerows(out)
    keep = {r["release_date"] for r in out}
    with open(os.path.join(DATA, "sales_split.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "release_date", "core_organic", "acquisitions", "commodity"])
        w.writeheader()
        w.writerows([s for s in splits if s["release_date"] in keep])
    print(len(out), "quarters written")


if __name__ == "__main__":
    main()
