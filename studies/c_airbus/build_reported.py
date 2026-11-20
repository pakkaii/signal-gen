"""Builds reported.csv: single-quarter revenue of Airbus's commercial aircraft segment.

Airbus publishes cumulative figures (Q1, H1, nine months, full year). Single quarters are
derived only by subtraction of those published cumulative figures:
    Q2 = H1 - Q1,  Q3 = 9M - H1,  Q4 = FY - 9M.
The inputs are data/releases_*.csv, transcribed from Airbus's own results releases (one URL per
row). Run from the project folder:
    .venv/Scripts/python -I studies/c_airbus/build_reported.py
"""
import csv
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
rel = pd.concat(pd.read_csv(p) for p in sorted((HERE / "data").glob("releases_*.csv")))
rel["year"] = rel.period.str[:4].astype(int)
rel["k"] = rel.period.str[5:].map({"Q1": 1, "H1": 2, "9M": 3, "FY": 4})
rel = rel.set_index(["year", "k"]).sort_index()

QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
PREV = {2: "Q1", 3: "H1", 4: "9M"}
rows = []
for (y, k), r in rel.iterrows():
    if k == 1:
        val, note = r.seg_rev_cur, "Q1 as published"
    else:
        if (y, k - 1) not in rel.index:
            continue
        val = r.seg_rev_cur - rel.loc[(y, k - 1), "seg_rev_cur"]
        note = (f"derived: {r.period} cumulative {r.seg_rev_cur:.0f} minus {y}-{PREV[k]} "
                f"cumulative {rel.loc[(y, k - 1), 'seg_rev_cur']:.0f} (EUR m)")
    if y <= 2017:
        note += "; segment then named Commercial Aircraft, pre-IFRS 15 basis (restated in 2018)"
    rows.append({"period_end": f"{y}-{QEND[k]}", "reported_value": round(float(val), 1),
                 "release_date": r.release_date, "source_url": r.url, "note": note})

with open(HERE / "reported.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
    w.writeheader()
    w.writerows(rows)
print(len(rows), "quarters written to reported.csv")
