"""Tests the store-finder count against what each company reported.

For every reported period, takes the store-finder count at the last usable weekly run on or
before the period end (within 21 days), and checks:
  1. level match: store-finder count divided by the reported count;
  2. net openings: store-finder change over the period against the reported change;
  3. lead: how many days before the company's release the store-finder figure was available.

Run after get_panel.py and series.py:
    .venv/Scripts/python -I studies/store_counts/analyse.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
D = HERE / "data"

w = pd.read_csv(D / "series_weekly.csv", index_col=0, parse_dates=True)
frames = [pd.read_csv(f, parse_dates=["period_end", "release_date"]) for f in sorted(D.glob("reported_*.csv"))]
rep = pd.concat(frames, ignore_index=True)
rep = rep.dropna(subset=["reported_count"]).sort_values(["company", "period_end"])
rep["reported_count"] = rep["reported_count"].astype(float)

rows = []
for (company, g) in rep.groupby("company"):
    if company not in w.columns:
        continue
    s = w[company]
    prev_finder = prev_rep = None
    for _, r in g.iterrows():
        win = s[(s.index <= r.period_end) & (s.index > r.period_end - pd.Timedelta(days=21))].dropna()
        finder = win.iloc[-1] if len(win) else np.nan
        finder_date = win.index[-1] if len(win) else pd.NaT
        rows.append({
            "company": company, "period_end": r.period_end.date(), "reported": r.reported_count,
            "finder": finder, "ratio": finder / r.reported_count if finder == finder else np.nan,
            "rep_change": r.reported_count - prev_rep if prev_rep is not None else np.nan,
            "finder_change": finder - prev_finder if (prev_finder is not None and finder == finder and prev_finder == prev_finder) else np.nan,
            "lead_days": (r.release_date - r.period_end).days if pd.notna(r.release_date) else np.nan,
        })
        prev_rep, prev_finder = r.reported_count, finder

t = pd.DataFrame(rows)
t.to_csv(D / "comparison.csv", index=False)


BAND = 0.05  # a period is "in step" if the store-finder level is within 5% of the reported level, after the usual gap


def summarise(g):
    g = g.copy()
    ok = g.dropna(subset=["ratio"])
    med = ok.ratio.median() if len(ok) else np.nan
    # in step: this period and the one before both within the band, so the change is not a scope break
    g["in_step"] = (g.ratio / med - 1).abs() <= BAND
    g["prev_in_step"] = g["in_step"].shift(1, fill_value=False)
    ch = g[g.in_step & g.prev_in_step].dropna(subset=["rep_change", "finder_change"])
    # the simple forecast to beat: this period's openings equal last period's reported openings
    g["naive"] = g.rep_change.shift(1)
    ch = ch.join(g["naive"])
    ch = ch.dropna(subset=["naive"])
    corr = ch.rep_change.corr(ch.finder_change) if len(ch) >= 4 else np.nan
    err_finder = (ch.finder_change - ch.rep_change).abs()
    err_naive = (ch.naive - ch.rep_change).abs()
    wins = int((err_finder < err_naive).sum())
    return pd.Series({
        "periods_reported": len(g),
        "periods_with_finder": len(ok),
        "median_level_ratio": round(med, 3) if med == med else np.nan,
        "periods_in_step": int(g.in_step.sum()),
        "openings_periods_tested": len(ch),
        "openings_correlation": round(corr, 2) if corr == corr else np.nan,
        "mean_abs_error_finder": round(err_finder.mean(), 1) if len(ch) else np.nan,
        "mean_abs_error_naive": round(err_naive.mean(), 1) if len(ch) else np.nan,
        "finder_beats_naive": f"{wins} of {len(ch)}" if len(ch) else "",
        "median_reported_openings": round(ch.rep_change.abs().median(), 1) if len(ch) else np.nan,
        "median_lead_days": g.lead_days.median(),
    })


summary = t.groupby("company").apply(summarise, include_groups=False)
summary.to_csv(D / "summary.csv")
pd.set_option("display.width", 220)
print(summary.to_string())
