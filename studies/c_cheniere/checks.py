"""Side checks for the Cheniere deep test (no forecasting):
  1. Vintage: the official cargo list as published in November 2023 against today's file, for months to August 2023.
  2. Ratio of Cheniere's reported figure to the official list, by year (drift).
  3. Share of each quarter's volume by month (is the quarter even?).
  4. Other terminals on the same waterways in the official list (who else shows up in a port-level count).
  .venv/Scripts/python -I studies/c_cheniere/checks.py
"""
import pathlib
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
pd.set_option("display.width", 220, "display.max_columns", 30, "display.max_rows", 200)
HERE = pathlib.Path(__file__).resolve().parent
D = HERE / "data"

new = pd.read_excel(D / "doe_lng_details_latest.xlsx", sheet_name="By Vessel and ISO Container")
new.columns = ["date", "company", "docket", "term", "activity", "gas", "supplier", "mode", "tanker", "point", "country", "mmcf", "contig"]
new["date"] = pd.to_datetime(new.date)
old = pd.read_excel(D / "doe_lng_monthly_2023-08.xlsx", sheet_name="LNG Exports - Repository", header=9)
old = old.rename(columns={"Date of Departure": "date", "Departure Terminal": "point", "Volume (Mcf of Natural Gas)": "mcf", "Name of Tanker": "tanker"})
old["date"] = pd.to_datetime(old.date, errors="coerce")
old = old[old.date.notna()]
print("Old file terminals:", old.point.value_counts().head(8).to_dict())
o = old[old.point.astype(str).str.contains("Sabine|Corpus")]
n = new[new.point.isin(["Sabine Pass, LA", "Corpus Christi, TX"]) & (new["mode"] == "Vessel") & (new.date <= "2023-08-31")]
om = o.groupby(o.date + pd.offsets.MonthEnd(0)).mcf.sum() / 1000
nm = n.groupby(n.date + pd.offsets.MonthEnd(0)).mmcf.sum()
c = pd.DataFrame({"published_nov_2023": om, "today": nm}).dropna()
c["diff_pct"] = (c.today / c.published_nov_2023 - 1) * 100
print(f"1. Vintage check, {len(c)} months to Aug 2023: months differing by more than 0.5%: {(c.diff_pct.abs() > 0.5).sum()};"
      f" largest {c.diff_pct.abs().max():.2f}%; last three months of the old file: {c.diff_pct.tail(3).round(2).tolist()}")

R = pd.read_csv(HERE / "reported.csv", parse_dates=["period_end"]).set_index("period_end")
M = pd.read_csv(HERE / "monthly.csv", parse_dates=["month"]).set_index("month")
Q = M[["doe_mmcf", "doe_cargoes", "doe_mmcf_spl", "doe_mmcf_ccl", "pw_calls_sabine"]].resample(pd.offsets.QuarterEnd()).sum(min_count=3)
J = R.join(Q).dropna(subset=["doe_mmcf"])
J = J[J.index >= "2017-01-01"]
J["btu_per_cf"] = J.reported_value / J.doe_mmcf * 1e6
J["cargo_ratio"] = J.cargoes / J.doe_cargoes
J["sabine_calls_per_spl_cargo"] = J.pw_calls_sabine / (J.doe_mmcf_spl / (J.doe_mmcf / J.doe_cargoes))
print("2. Reported TBtu per million cubic feet on the official list (x1e6 = Btu per cubic foot) and reported / official cargoes, by year:")
print(J.groupby(J.index.year)[["btu_per_cf", "cargo_ratio", "sabine_calls_per_spl_cargo"]].mean().round(4).to_string())
print("   last six quarters:"); print(J[["reported_value", "doe_mmcf", "btu_per_cf", "cargoes", "doe_cargoes", "cargo_ratio"]].tail(6).round(4).to_string())

m = M[["doe_mmcf"]].copy()
m["q"] = m.index + pd.offsets.QuarterEnd(0)
m["pos"] = (m.index.month - 1) % 3 + 1
sh = m.pivot(index="q", columns="pos", values="doe_mmcf").dropna()
sh = sh[sh.index >= "2018-01-01"]
sh = sh.div(sh.sum(axis=1), axis=0) * 100
print("3. Share of the quarter's volume in its 1st, 2nd, 3rd month: median", sh.median().round(1).tolist(), "lowest", sh.min().round(1).tolist(), "highest", sh.max().round(1).tolist())
print("   quarters where the first month, scaled by days, misses the quarter by more than 5%:",
      int(((sh[1] / (100 / 3) - 1).abs() > 0.05).sum()), "of", len(sh))
v = new[(new["mode"] == "Vessel") & new.point.isin(["Golden Pass, TX", "Cameron, LA", "Cameron (Calcasieu Pass), LA", "Plaquemines, LA"])]
print("4. First and latest cargo, and cargo rows, at other Gulf terminals in the official list:")
print(v.groupby("point").date.agg(["min", "max", "size"]).to_string())
print("   months differing by more than 0.5% between the two vintages:")
print(c[c.diff_pct.abs() > 0.5].round(1).to_string())
