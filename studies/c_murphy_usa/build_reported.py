"""Read Murphy USA's earnings releases (8-K item 2.02 exhibits saved by
get_data.py) and write reported.csv: the retail fuel margin in cents per
gallon for each quarter, with the first date it was published.

The quarter is the one that ended just before the filing month (a release
filed in Jan/Feb is for 31 Dec, Apr/May for 31 Mar, and so on). When a
quarter has more than one release (a preliminary one first), the first is
kept as the release date and the value is taken from the full release, and
the note says so.
"""
import csv
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
REL = DATA / "filings"

PAT = re.compile(
    r"(?i)(?:Retail fuel margin|(?<!Total )Fuel margin)\s*\(cpg[^)]*\)\s*"
    r"(\(?-?[\d.]+\)?)\s+(\(?-?[\d.]+\)?)")


def text(path):
    t = path.read_text(encoding="utf-8", errors="ignore")
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    t = re.sub(r"\s+", " ", t)
    # the HTML splits numbers and words with stray spaces ("2 4.6", "c pg")
    return t


def num(s):
    neg = s.startswith("(")
    v = float(s.strip("()"))
    return -v if neg else v


def quarter_end(fdate):
    y, m = int(fdate[:4]), int(fdate[5:7])
    if m <= 3:
        return f"{y - 1}-12-31"
    if m <= 6:
        return f"{y}-03-31"
    if m <= 9:
        return f"{y}-06-30"
    return f"{y}-09-30"


def main():
    index = json.loads((DATA / "filing_index.json").read_text())
    # Q2 2022's release was filed under item 7.01, not 2.02: also take any
    # 8-K exhibit named like the releases (exh991_MMDDYYYY...)
    rel = [r for r in index if r["form"] == "8-K" and (
        "2.02" in r["items"] or re.match(r"(?i)exh99\d?_\d{8}", r["doc"]))]
    found = {}
    for r in rel:
        if r["doc"] == r["primary"]:
            continue  # the 8-K cover page; the release is the exhibit
        t = text(REL / r["file"])
        m = PAT.search(t)
        q = quarter_end(r["filing_date"])
        found.setdefault(q, []).append({**r, "value": num(m.group(1)) if m else None,
                                        "prior_col": num(m.group(2)) if m else None,
                                        "snippet": m.group(0) if m else ""})
    rows = []
    for q in sorted(found):
        cands = sorted(found[q], key=lambda c: c["filing_date"])
        with_val = [c for c in cands if c["value"] is not None]
        first = cands[0]["filing_date"]
        if not with_val:
            print("NO VALUE", q, [c["file"] for c in cands])
            continue
        use = with_val[-1]   # the full (latest) release for that quarter
        note = ""
        if first == "2021-01-20":
            note = ("preliminary release on 2021-01-20 gave total fuel contribution "
                    "(19.8 cpg) but not the retail margin; value from release of "
                    + use["filing_date"])
        elif len({c["filing_date"] for c in cands}) > 1:
            note = ("earlier release on " + first + "; value from release of "
                    + use["filing_date"])
        rows.append({"period_end": q, "reported_value": use["value"],
                     "release_date": first, "source_url": use["url"], "note": note})
        print(q, use["value"], "(prior-year col", use["prior_col"], ")", first,
              use["file"], "|", use["snippet"][:60])
    with open(HERE / "reported.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "reported_value",
                                          "release_date", "source_url", "note"])
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "quarters written")


if __name__ == "__main__":
    main()
