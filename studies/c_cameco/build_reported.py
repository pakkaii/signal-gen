"""Builds reported.csv: Cameco's average realized uranium price (US$/lb) for each quarter.

Input: data/releases_*.csv, transcribed from Cameco's quarterly results releases and MD&As as
filed on SEC EDGAR (6-K). Each value is the three-month figure for the uranium segment; Q4 is
the three-months-ended-31-December figure in the annual release. Run from the project folder:
    .venv/Scripts/python -I studies/c_cameco/build_reported.py
"""
import csv
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
rel = pd.concat(pd.read_csv(p) for p in sorted((HERE / "data").glob("releases_*.csv")))
rel = rel.sort_values("quarter_end")
rows = []
for r in rel.itertuples():
    url = str(r.url).split(" ; ")[0].replace("NR: ", "").strip()
    note = f"uranium segment, three months; C${r.realized_cad_lb}/lb; sales {r.sales_mlb} Mlb"
    rows.append({"period_end": r.quarter_end, "reported_value": r.realized_usd_lb,
                 "release_date": r.release_date, "source_url": url, "note": note})
with open(HERE / "reported.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
    w.writeheader()
    w.writerows(rows)
print(len(rows), "quarters written to reported.csv")
