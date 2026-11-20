"""Turn data/reported_collected.csv (gathered by hand from EVgo's SEC filings)
into the two standard files:
  reported.csv            stalls in operation at quarter end
  reported_new_stalls.csv new stalls placed in operation in the quarter (gross)
Values that were not disclosed are left out, never estimated.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data", "reported_collected.csv")
COLS = ["period_end", "reported_value", "release_date", "source_url", "note"]


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
    for col, name in [("stalls_in_operation", "reported.csv"),
                      ("new_stalls_added", "reported_new_stalls.csv")]:
        with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(COLS)
            n = 0
            for r in rows:
                if not r[col].strip():
                    continue
                w.writerow([r["period_end"], r[col], r["release_date"], r["source_url"], r["note"]])
                n += 1
        print(name, n, "rows")


if __name__ == "__main__":
    main()
