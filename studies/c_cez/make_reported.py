"""Turn data/reported_collected.csv (CEZ's cumulative Q1 / H1 / 9M / FY figures,
gathered from CEZ's results files) into single-quarter figures:
  Q1 = Q1, Q2 = H1 - Q1, Q3 = 9M - H1, Q4 = FY - 9M
Values as first reported (not later restatements). A derived quarter's release
date is the date of the cumulative figure it comes from.
Writes reported.csv (total gross generation, TWh) and reported_nuclear.csv.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data", "reported_collected.csv")
COLS = ["period_end", "reported_value", "release_date", "source_url", "note"]
QEND = {"Q1": "03-31", "H1": "06-30", "9M": "09-30", "FY": "12-31"}
PREV = {"H1": "Q1", "9M": "H1", "FY": "9M"}
QNAME = {"Q1": "Q1", "H1": "Q2", "9M": "Q3", "FY": "Q4"}


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
    cum = {}
    for r in rows:
        kind, year = r["period_label"].split()
        cum[(int(year), kind)] = r
    for col, name in [("total_generation_twh", "reported.csv"), ("nuclear_twh", "reported_nuclear.csv")]:
        with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(COLS)
            n = 0
            for (year, kind), r in sorted(cum.items(), key=lambda k: (k[0][0], list(QEND).index(k[0][1]))):
                v = float(r[col])
                if kind != "Q1":
                    p = cum.get((year, PREV[kind]))
                    if p is None:
                        continue
                    v -= float(p[col])
                    note = f"{QNAME[kind]} {year} derived: {kind} {r[col]} minus {PREV[kind]} {p[col]} TWh (cumulative figures as first reported); gross, CEZ Group incl. foreign plants"
                else:
                    note = f"Q1 {year} as reported (single quarter); gross, CEZ Group incl. foreign plants"
                w.writerow([f"{year}-{QEND[kind]}", round(v, 4), r["release_date"], r["source_url"], note])
                n += 1
        print(name, n, "rows")


if __name__ == "__main__":
    main()
