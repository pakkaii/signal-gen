"""Reads Rio Tinto's quarterly production reports (6-K exhibits saved by get_data.py sec) and writes
reported.csv (Pilbara shipments, 100% basis, million tonnes) and reported_share.csv (Rio Tinto's share).

  .venv/Scripts/python -I studies/c_rio_tinto/make_reported.py

The quarter is taken from the filing date (January -> the quarter ended 31 December, and so on); the value is
the first number after "Pilbara iron ore shipments (100% basis) Mt" in the headline table. Nothing is estimated.
"""
import csv
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
QEND = {1: "12-31", 4: "03-31", 7: "06-30", 10: "09-30"}


def flat(path):
    t = path.read_text("utf-8", "replace")
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)


def main():
    index = json.loads((DATA / "sec_index.json").read_text())
    rows, share, seen = [], [], set()
    for x in sorted(index, key=lambda r: r["filing_date"]):
        if not x["file"]:
            continue
        t = flat(DATA / "sec" / x["file"])
        # from 2026 the same line is headed "sales" (footnote: includes material shipped to the portside trading facility)
        m = re.search(r"Pilbara iron ore (shipments|sales)\d? \(100% basis\)\s*Mt\d*\s+([\d.]+)", t)
        if not m:                                   # 2015 and early 2016 headline tables give the global figure only
            print("no Pilbara shipments line:", x["file"])
            continue
        y, mo = int(x["filing_date"][:4]), int(x["filing_date"][5:7])
        pe = f"{y - 1 if mo == 1 else y}-{QEND[mo]}"
        if pe in seen:
            print("second document for", pe, "ignored:", x["file"])
            continue
        seen.add(pe)
        q = f"Q{ {1: 4, 4: 1, 7: 2, 10: 3}[mo]} {pe[:4]}"
        if not re.search(q[:2] + r"\s*[^\w\s]?\s*(20)?" + pe[2:4], t[:60000]):
            print("WARNING: quarter label", q, "not found in", x["file"])
        rows.append({"period_end": pe, "reported_value": m.group(2), "release_date": x["filing_date"], "source_url": x["url"],
                     "note": f"Pilbara iron ore {m.group(1)} (100% basis), Mt; 6-K filing date used as the release date"})
        if pe == "2020-09-30":      # the July 2020 filing is images only: Q2 2020 = nine-month total less Q3 less Q1, all printed
            y9 = re.search(r"Pilbara iron ore shipments \(100% basis\)\s*Mt\s*[\d.]+\s*[-+]?\d+\s*%\s*[-+]?\d+\s*%\s*([\d.]+)", t)
            q1 = next(r for r in rows if r["period_end"] == "2020-03-31")
            rows.append({"period_end": "2020-06-30", "reported_value": f"{float(y9.group(1)) - float(m.group(2)) - float(q1['reported_value']):.1f}",
                         "release_date": "2020-07-17", "source_url": x["url"],
                         "note": f"derived: nine months {y9.group(1)} less Q3 {m.group(2)} less Q1 {q1['reported_value']} (the 17 July 2020 6-K is images only; "
                                 "release date is that filing's date, https://www.sec.gov/Archives/edgar/data/863064/000162828020010381/); rounding +/-0.1"})
        s = re.search(r"Total Pilbara (?:shipments|sales)\s*\d?\s+([\d.]+)", t)
        if s and 0.7 < float(s.group(1)) / float(m.group(2)) < 0.9:      # a sanity band: Rio owns roughly 83% of the system
            share.append({"period_end": pe, "rio_share_mt": s.group(1), "source_url": x["url"]})
    rows.sort(key=lambda r: r["period_end"])
    for name, rr in (("reported.csv", rows), ("reported_share.csv", share)):
        with open(HERE / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rr[0]))
            w.writeheader()
            w.writerows(rr)
    for r in rows:
        print(r["period_end"], r["reported_value"], r["release_date"])
    print(len(rows), "quarters;", len(share), "with Rio's share")


if __name__ == "__main__":
    main()
