"""Read the downloaded Avis earnings releases and write reported.csv.

For each quarterly release, takes the Americas "Revenue per Day" for the three
months (current year and prior year, both as printed in that same release).
"""
import csv
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
REL = os.path.join(DATA, "releases")


def lines_of(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    t = re.sub(r"(?i)</(tr|p|div)>|<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", " | ", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t).replace("\xa0", " ")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"(\| ?)+", "| ", t)
    return [l.strip() for l in t.split("\n") if l.strip() and l.strip() != "|"]


MONTH = {"March": 3, "June": 6, "September": 9, "December": 12}


def quarter_end(release_date, lines):
    """Quarter reported in a release, from its date, checked against the text."""
    y, m = int(release_date[:4]), int(release_date[5:7])
    if m <= 3:
        y, q = y - 1, 4
    else:
        q = (m - 1) // 3
    name = ["March 31", "June 30", "September 30", "December 31"][q - 1]
    text = " ".join(lines)
    if not re.search(rf"{name}, {y}", text):
        return None
    return f"{y}-{q * 3:02d}-{name.split()[1]}"


SEG = re.compile(r"^\|?\s*(Americas|International|Total|Total Company)\s*\|?$")
RPD = re.compile(r"^\|?\s*(Time (and|&) Mileage )?Revenue per Day(.*)$", re.I)


def americas_rpd(lines):
    """First Americas RPD row of the key-metrics table: (current, prior, label).

    Prefers the plain row; falls back to the row 'excluding exchange rate effects'
    when that is the only Americas row (some 2020-2021 releases)."""
    found = []
    seg = None
    for i, l in enumerate(lines):
        m = SEG.match(l)
        if m:
            seg = m.group(1)
            continue
        m = RPD.match(l)
        if m and seg == "Americas":
            rest = " ".join(lines[i:i + 12])
            nums = re.findall(r"\$\s*\|?\s*(\d[\d,]*\.\d\d)", rest)
            if len(nums) >= 2:
                label = l[:90]
                found.append((float(nums[0]), float(nums[1]), label, "excluding" in l.lower()))
    plain = [f for f in found if not f[3]]
    pick = plain[0] if plain else (found[0] if found else None)
    return pick


def main():
    filings = json.load(open(os.path.join(DATA, "filings.json")))
    rows = []
    for fl in filings:
        for n in fl["exhibits"]:
            lines = lines_of(os.path.join(REL, f"{fl['date']}_{n}"))
            qe = quarter_end(fl["date"], lines)
            r = americas_rpd(lines)
            print(fl["date"], n, qe, r)
            if qe and r:
                rows.append({"period_end": qe, "reported_value": r[0], "release_date": fl["date"],
                             "source_url": fl["base"] + n,
                             "note": f"Americas, three months, USD; row '{r[2].strip('| ')}'; "
                                     f"prior-year value in same release: {r[1]}"})
    # keep the first full release per quarter
    seen, out = set(), []
    for r in sorted(rows, key=lambda r: r["release_date"]):
        if r["period_end"] not in seen:
            seen.add(r["period_end"])
            out.append(r)
    with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
        w.writeheader()
        w.writerows(out)
    print(len(out), "quarters written")


if __name__ == "__main__":
    main()
