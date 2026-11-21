"""Find every Landstar disclosure (8-K, 2015 on) that gives truck loads or truck revenue per load
for a quarter before that quarter's earnings release.

Writes data/early_disclosures.csv: one row per disclosure, with the quarter it refers to,
the kind of disclosure, how many weeks of the quarter it covers, and the key sentences.

Kinds:
  mid-quarter update  an 8-K (items 7.01 / 2.02) between releases with quarter-to-date trends
  preliminary results an 8-K giving the quarter's results ahead of the full release
  early-quarter trend the previous quarter's earnings release, describing the first few
                      weeks of the new quarter (published only 3 to 5 weeks into it)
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
WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
           "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "few": 3, "several": 3}


def quarter_containing(date):
    """Calendar quarter end of the quarter the date falls in."""
    y, m = int(date[:4]), int(date[5:7])
    qm = ((m - 1) // 3 + 1) * 3
    return f"{y}-{qm:02d}-{calendar.monthrange(y, qm)[1]}"


def sentences(t):
    return re.split(r"(?<=[.])\s+(?=[A-Z\"(])", t)


def main():
    filings = json.load(open(os.path.join(DATA, "filings.json")))
    rep = {r["period_end"]: r for r in csv.DictReader(open(os.path.join(DATA, "reported_detail.csv")))}
    release_dates = {r["release_date"] for r in rep.values()}
    out = []
    for fl in filings:
        if fl["date"] < "2015-01-01":
            continue
        for name in fl["exhibits"]:
            path = os.path.join(REL, f"{fl['date']}_{name}")
            if not os.path.exists(path) or "ex992" in name.lower() or "ex993" in name.lower():
                continue
            t = rows.text(path)
            hits = [s for s in sentences(t)
                    if re.search(r"load", s, re.I)
                    and re.search(r"(first|through) [\w-]+ (fiscal )?(weeks|months)|preliminary|expects to report"
                                  r"|currently trending|trending (above|below)", s, re.I)
                    and re.search(r"percent|%|range|equal|flat|approximately", s, re.I)
                    and len(s) < 1500]
            if not hits:
                continue
            if fl["date"] in release_dates:
                kind = "early-quarter trend"
                quarter = quarter_containing(fl["date"])
            elif re.search(r"preliminary, unaudited|preliminary results", t[:3000], re.I):
                kind = "preliminary results"
                quarter = [k for k in sorted(rep) if k < fl["date"]][-1]
            else:
                kind = "mid-quarter update"
                quarter = quarter_containing(fl["date"])
                # an update in the first days of a quarter (e.g. 2 to 5 April) is about the quarter just ended
                if int(fl["date"][8:10]) <= 10 and fl["date"][5:7] in ("01", "04", "07", "10"):
                    y, m = int(fl["date"][:4]), int(fl["date"][5:7]) - 1
                    if m <= 0:
                        y, m = y - 1, m + 12
                    quarter = f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]}"
            weeks = None
            scope = hits if kind == "early-quarter trend" else sentences(t)  # updates: weeks often in another sentence
            for s in scope:
                if kind != "early-quarter trend" and not re.search(r"load", s, re.I):
                    continue
                m = re.search(r"first ([\w-]+) (?:fiscal )?weeks", s, re.I)
                if m and m.group(1).lower() in WORDNUM:
                    weeks = max(weeks or 0, WORDNUM[m.group(1).lower()])
                elif m and m.group(1).isdigit():
                    weeks = max(weeks or 0, int(m.group(1)))
                m = re.search(r"first ([\w-]+) (?:fiscal )?months", s, re.I)
                if m and m.group(1).lower() in WORDNUM:
                    weeks = max(weeks or 0, round(WORDNUM[m.group(1).lower()] * 4.33))
            if kind == "preliminary results":
                weeks = 13
            gives = []
            j = " ".join(hits).lower()
            if re.search(r"number of loads|loads hauled|load volume|truckload volume|loadings", j):
                gives.append("loads")
            if "revenue per load" in j:
                gives.append("revenue per load")
            out.append({"date": fl["date"], "quarter": quarter, "kind": kind,
                        "weeks_covered": weeks if weeks is not None else "",
                        "gives": " and ".join(gives), "url": fl["base"] + name,
                        "text": " || ".join(h.strip() for h in hits)[:1500]})
            break
    with open(os.path.join(DATA, "early_disclosures.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        if r["kind"] != "early-quarter trend":
            print(r["date"], r["quarter"], r["kind"], r["weeks_covered"], "wk |", r["gives"], "|", r["text"][:600])
            print()
    print(len(out), "disclosures;", sum(r["kind"] == "early-quarter trend" for r in out), "early-quarter trends in releases")

    # reported.csv / reported_loads.csv: release_date becomes the earliest disclosure that gives the figure away
    give = {}
    for r in out:
        if r["kind"] in ("mid-quarter update", "preliminary results"):
            give[r["quarter"]] = min(give.get(r["quarter"], r["date"]), r["date"])
    for fname in ("reported.csv", "reported_loads.csv"):
        path = os.path.join(HERE, fname)
        recs = list(csv.DictReader(open(path, encoding="utf-8")))
        for rec in recs:
            er = rep[rec["period_end"]]["release_date"]
            rec["release_date"] = er
            rec["note"] = rec["note"].split("; earnings release")[0]
            if rec["period_end"] in give and give[rec["period_end"]] < er:
                rec["release_date"] = give[rec["period_end"]]
                rec["note"] += f"; earnings release {er}, figure given away earlier by 8-K of {give[rec['period_end']]}"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(recs[0]))
            w.writeheader()
            w.writerows(recs)
    print("release dates moved earlier for", len(give), "quarters in reported.csv and reported_loads.csv")


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    main()
