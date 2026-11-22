"""Turns registrations_monthly.csv and panel.csv into features.csv: one row per company, quarter and horizon
(30, 14, 7 and 1 days before the company's release), using only counts already public on that day.

Run:  .venv/Scripts/python -I studies/f_car_registrations/features.py

For each source (acea = Europe-wide, kba = Germany, fin = Finland), with D = reported deliveries and R = registrations:
  <src>_months   how many of the quarter's three months were public
  <src>_growth   public months against the same months a year earlier (percent)   -> forecaster "growth, no ratio"
  <src>_f1       public months scaled to a full quarter (by last year's pattern) x the last known D/R ratio,
                 as growth on the year-ago D                                        -> the no-fit solo forecaster
  <src>_f2       the same with the average of the last four known ratios
  <src>_ratio    D / R for the full quarter (known only afterwards; used for later quarters and for the first check)
  acea_lag_growth  Europe-wide growth with the three months moved one month earlier (registration after hand-over)
  blend_growth     Europe-wide where public, otherwise that month's German growth applied to last year's Europe-wide count
"""
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
HORIZONS = (30, 14, 7, 1)
SOURCES = ("acea", "kba", "fin")


def main():
    reg = pd.read_csv(HERE / "registrations_monthly.csv", parse_dates=["month", "pub"])
    panel = pd.read_csv(HERE / "panel.csv", parse_dates=["period_end", "release_date"])
    R = {(s, c): g.set_index("month") for (s, c), g in reg.groupby(["source", "series"])}
    rows = []
    for co, p in panel.groupby("company"):
        p = p.set_index("period_end").sort_index()
        D = p.value
        growth = (D / D.shift(4, freq="QE") - 1) * 100
        growth = pd.Series({q: (D[q] / D.get(q - pd.offsets.QuarterEnd(4), np.nan) - 1) * 100 for q in D.index})

        def full_quarter(src, q, shift=0):
            g = R.get((src, co))
            ms = [q - pd.offsets.MonthBegin(k) - pd.DateOffset(months=shift) for k in (3, 2, 1)]
            if g is None or not all(m in g.index for m in ms):
                return np.nan
            return float(g.loc[ms, "n"].sum())

        ratio = {src: pd.Series({q: D[q] / full_quarter(src, q) for q in D.index}) for src in SOURCES}
        for q in D.index:
            rel = p.release_date[q]
            prev = [x for x in (q - pd.offsets.QuarterEnd(k) for k in (1, 2, 3, 4)) if x in D.index]
            last_g = next((growth[x] for x in prev if pd.notna(growth[x])), np.nan)
            d4 = D.get(q - pd.offsets.QuarterEnd(4), np.nan)
            for h in HORIZONS:
                asof = rel - pd.Timedelta(days=h)
                row = {"company": co, "period_end": q, "release_date": rel, "release_estimated": p.release_estimated[q], "h": h,
                       "asof": asof, "value": D[q], "growth": growth[q], "last_growth": last_g}
                pub_m = {}
                for src in SOURCES:
                    g = R.get((src, co))
                    ms = [q - pd.offsets.MonthBegin(k) for k in (3, 2, 1)]
                    for name, shift in ((src, 0), (src + "_lag", 1)):
                        if g is None or (shift and src != "acea"):
                            continue
                        mm = [m - pd.DateOffset(months=shift) for m in ms]
                        ok = [m for m in mm if m in g.index and g.pub[m] <= asof and (m - pd.DateOffset(years=1)) in g.index]
                        ly_all = [m - pd.DateOffset(years=1) for m in mm]
                        if shift == 0:
                            pub_m[src] = ok
                            row[src + "_months"] = len(ok)
                            row[src + "_last_month_public"] = g.pub[ok[-1]] if ok else pd.NaT
                        if not ok:
                            continue
                        cur = g.n[ok].sum()
                        ly = g.n[[m - pd.DateOffset(years=1) for m in ok]].sum()
                        row[name + "_growth"] = (cur / ly - 1) * 100
                        if shift == 0 and all(m in g.index for m in ly_all):
                            est = cur * g.n[ly_all].sum() / ly
                            rr = [ratio[src][x] for x in prev if pd.notna(ratio[src].get(x, np.nan))]
                            if rr and pd.notna(d4):
                                row[src + "_f1"] = (est * rr[0] / d4 - 1) * 100
                                if len(rr) >= 2:
                                    row[src + "_f2"] = (est * np.mean(rr) / d4 - 1) * 100
                    row[src + "_ratio"] = ratio[src].get(q, np.nan)
                a, k = R.get(("acea", co)), R.get(("kba", co))            # blend: Europe-wide, then Germany for missing months
                if a is not None and k is not None:
                    num = den = 0.0
                    good = True
                    for m in [q - pd.offsets.MonthBegin(j) for j in (3, 2, 1)]:
                        ly = m - pd.DateOffset(years=1)
                        if ly not in a.index:
                            good = False
                            break
                        den += a.n[ly]
                        if m in pub_m.get("acea", []):
                            num += a.n[m]
                        elif m in pub_m.get("kba", []) and ly in k.index:
                            num += a.n[ly] * k.n[m] / k.n[ly]
                        else:
                            good = False
                            break
                    if good:
                        row["blend_growth"] = (num / den - 1) * 100
                rows.append(row)
    f = pd.DataFrame(rows).sort_values(["company", "period_end", "h"], ascending=[True, True, False])
    num = f.select_dtypes("number").columns
    f[num] = f[num].round(4)
    f.to_csv(HERE / "features.csv", index=False)
    one = f[f.h == 1]
    print(one.groupby("company")[["growth", "acea_f1", "acea_f2", "acea_growth", "kba_growth", "kba_f1", "fin_growth", "blend_growth", "acea_lag_growth"]].count().to_string())
    print(one.groupby("company")[["acea_months", "kba_months", "fin_months"]].mean().round(2).to_string())


if __name__ == "__main__":
    main()
