"""Study 6 one-day test: unusual drops in tanker calls at Skoldvik (Neste Porvoo).

Reads data/daily_port1015_skoldvik.csv (from get_data.py) and prints:
  - quarterly tanker calls per year
  - 4-week spells where tanker calls were more than 2 standard deviations
    below the same time of year in the other years (z-score < -2)
  - the same with 2020-2023 removed (from both the tested and comparison years)

"Same time of year" = the same ISO week +/- 2 weeks in every other year, so
each comparison uses 5 weeks x (number of other years) values, which keeps the
standard deviation from being driven by just a handful of numbers.
Run:  .venv/Scripts/python -I studies/6_baltic_shipping/analyse.py
"""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(HERE, "data", "daily_port1015_skoldvik.csv"),
                 parse_dates=["date"]).sort_values("date")
print(f"Daily rows: {len(df)}, {df.date.min().date()} to {df.date.max().date()}")

# ---- weekly counts (ISO weeks, Monday start), only complete 7-day weeks ----
iso = df.date.dt.isocalendar()
df["iy"], df["iw"] = iso.year.astype(int), iso.week.astype(int)
wk = (df.groupby(["iy", "iw"])
        .agg(start=("date", "min"), days=("date", "size"),
             calls=("portcalls_tanker", "sum"), imp=("import_tanker", "sum"))
        .reset_index())
wk = wk[(wk.days == 7) & (wk.iw <= 52)]
wk = wk.iloc[:-3]  # drop last 3 weeks: PortWatch revises the latest days
wk = wk.sort_values("start").reset_index(drop=True)
wk["calls4"] = wk.calls.rolling(4).sum()   # 4-week count ending this week
wk["imp4"] = wk.imp.rolling(4).sum()       # 4-week est. tanker import tonnes
print(f"Complete weeks used: {len(wk)}, weeks starting "
      f"{wk.start.min().date()} to {wk.start.max().date()}")
print(f"Tanker calls per week: mean {wk.calls.mean():.1f}, sd {wk.calls.std():.1f}")

# ---- quarterly totals from daily data, same cut-off ----
end = wk.start.max() + pd.Timedelta(days=6)
d = df[df.date <= end]
yq = d.pivot_table(index=d.date.dt.year, columns=d.date.dt.quarter,
                   values="portcalls_tanker", aggfunc="sum")
yq.columns = [f"Q{c}" for c in yq.columns]
yq["year"] = yq.sum(axis=1)
print(f"\nTanker calls per calendar quarter (data to {end.date()}; 2026 Q4 partial):")
print(yq.fillna(0).astype(int).to_string())


def zscores(col, excl):
    z, norm = np.full(len(wk), np.nan), np.full(len(wk), np.nan)
    for i, r in wk.iterrows():
        if np.isnan(r[col]) or r.iy in excl:
            continue
        dist = np.minimum(abs(wk.iw - r.iw), 52 - abs(wk.iw - r.iw))
        base = wk[(dist <= 2) & (wk.iy != r.iy) & (~wk.iy.isin(excl))][col].dropna()
        if len(base) >= 10:
            norm[i] = base.mean()
            z[i] = (r[col] - base.mean()) / base.std()
    return z, norm


def spells(col, z, norm):
    """Merge flagged 4-week windows that overlap into one spell."""
    rows, cur = [], None
    for i in np.where(z < -2)[0]:
        ws, we = wk.start[max(i - 3, 0)], wk.start[i] + pd.Timedelta(days=6)
        if cur and ws <= cur["end"] + pd.Timedelta(days=1):
            cur["end"] = we; cur["idx"].append(i)
        else:
            if cur:
                rows.append(cur)
            cur = {"start": ws, "end": we, "idx": [i]}
    if cur:
        rows.append(cur)
    out = []
    for s in rows:
        j = min(s["idx"], key=lambda k: z[k])
        out.append({"from": s["start"].date(), "to": s["end"].date(),
                    "flagged_wks": len(s["idx"]),
                    "worst_4wk": int(wk[col][j]) if col == "calls4" else f"{wk[col][j]/1e3:.0f}k t",
                    "normal_4wk": round(norm[j], 1) if col == "calls4" else f"{norm[j]/1e3:.0f}k t",
                    "pct_below": f"{100 * (1 - wk[col][j] / norm[j]):.0f}%",
                    "worst_z": round(z[j], 2)})
    return pd.DataFrame(out)


for label, excl in [("ALL YEARS 2019-2026", ()),
                    ("WITHOUT 2020-2023 (years 2019, 2024, 2025, 2026 only)",
                     (2020, 2021, 2022, 2023))]:
    for col, name in [("calls4", "tanker CALLS"), ("imp4", "est. tanker IMPORT tonnes")]:
        z, norm = zscores(col, excl)
        sp = spells(col, z, norm)
        n = np.sum(~np.isnan(z))
        print(f"\n=== {name}, 4-week z < -2, {label} ===")
        print(f"4-week windows tested: {n}, flagged: {int(np.sum(z < -2))} "
              f"({100 * np.sum(z < -2) / n:.1f}%), separate spells: {len(sp)}")
        if len(sp):
            print(sp.to_string(index=False))

print("\nFor reference: if counts were normally distributed, about 2.3% of "
      "windows would fall below z = -2 by chance.")
