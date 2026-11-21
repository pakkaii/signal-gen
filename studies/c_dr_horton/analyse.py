"""Test whether resale pending sales (Redfin), new construction sales (Zillow) and Lennar's
new orders forecast D.R. Horton's year-on-year growth in quarterly net sales orders.

Reads reported.csv and data/, prints the results. Run build_reported.py first.
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MIN_TRAIN = 8
# D.R. Horton reporting regions in the sun belt (fiscal 2025 10-K): South Central, Southeast, East, Southwest
# Louisiana is left out: Redfin has no pending sales for it.
DHI_STATES = ["Arkansas", "Oklahoma", "Texas", "Alabama", "Florida", "Mississippi", "Georgia",
              "North Carolina", "South Carolina", "Tennessee", "Arizona", "California", "Hawaii", "Nevada",
              "New Mexico"]
# Lennar quarters inflated by the CalAtlantic merger (closed 12 Feb 2018): year-on-year compares
# a merged company with Lennar alone, so they are left out of the Lennar signal.
LEN_MERGER = {"2018-02-28", "2018-05-31", "2018-08-31", "2018-11-30"}


def quarter_sum(df, value, months_used=3):
    """Sum a monthly series over each calendar quarter (= D.R. Horton fiscal quarter).
    months_used=2 keeps only the first two months of each quarter."""
    d = df.copy()
    d["q"] = d["month"].dt.to_period("Q")
    d = d[(d["month"].dt.month - 1) % 3 < months_used]
    g = d.groupby("q")[value].agg(["sum", "count"])
    g = g[g["count"] == months_used]["sum"]
    return g


def yoy(s):
    prev = s.copy()
    prev.index = prev.index + 4
    return (s / prev.reindex(s.index) - 1) * 100


def load():
    rep = pd.read_csv(os.path.join(HERE, "reported.csv"), parse_dates=["period_end", "release_date"])
    rep["q"] = rep["period_end"].dt.to_period("Q")
    rep = rep.set_index("q").sort_index()
    rep["y"] = yoy(rep["reported_value"])
    rep["naive"] = rep["y"].shift(1)

    # Redfin: pending sales, not seasonally adjusted, monthly
    rm = pd.read_csv(os.path.join(DATA, "redfin_monthly_country.csv"))
    rm = rm[rm["IS SEASONALLY ADJUSTED"].astype(str) == "False"]
    rm["month"] = pd.to_datetime(rm["PERIOD BEGIN"])
    rep["redfin_us"] = yoy(quarter_sum(rm, "PENDING SALES"))
    rs = pd.read_csv(os.path.join(DATA, "redfin_monthly_states.csv"),
                     usecols=["PERIOD BEGIN", "REGION NAME", "IS SEASONALLY ADJUSTED", "PENDING SALES"])
    rs = rs[(rs["IS SEASONALLY ADJUSTED"].astype(str) == "False") & rs["REGION NAME"].isin(DHI_STATES)]
    rs["month"] = pd.to_datetime(rs["PERIOD BEGIN"])
    st = rs.groupby("month")["PENDING SALES"].agg(["sum", "count"]).reset_index()
    st = st[st["count"] == len(DHI_STATES)].rename(columns={"sum": "pend"})
    rep["redfin_states"] = yoy(quarter_sum(st, "pend"))

    # Zillow: new construction sales count, United States row; first two months of each quarter only,
    # because the series is published about six weeks after each month ends.
    z = pd.read_csv(os.path.join(DATA, "zillow_new_con_sales_count.csv"))
    us = z[z["RegionName"] == "United States"].iloc[0]
    zm = pd.DataFrame({"month": pd.to_datetime([c for c in z.columns if c[:2] == "20"]),
                       "sales": [us[c] for c in z.columns if c[:2] == "20"]}).dropna()
    zm["month"] = zm["month"].dt.to_period("M").dt.to_timestamp()
    rep["zillow_2m"] = yoy(quarter_sum(zm, "sales", months_used=2))

    # Lennar: quarter ending one month before D.R. Horton's
    ln = pd.read_csv(os.path.join(DATA, "lennar_orders.csv"), parse_dates=["period_end", "release_date"])
    ln = ln.set_index("period_end").sort_index()
    ln_prev = ln["orders"].copy()
    ln_prev.index = ln_prev.index.map(lambda d: (d - pd.DateOffset(years=1)) + pd.offsets.MonthEnd(0))
    ln["yoy"] = (ln["orders"] / ln["orders"].reindex(ln.index.map(
        lambda d: (d - pd.DateOffset(years=1)) + pd.offsets.MonthEnd(0))).values - 1) * 100
    ln.loc[ln.index.strftime("%Y-%m-%d").isin(LEN_MERGER), "yoy"] = np.nan
    ln["dhi_q"] = (ln.index + pd.offsets.MonthEnd(1)).to_period("Q")
    ln = ln.reset_index().set_index("dhi_q")
    rep["lennar"] = ln["yoy"].reindex(rep.index)
    rep["lennar_release"] = ln["release_date"].reindex(rep.index)
    rep["lennar_days_before"] = (rep["release_date"] - rep["lennar_release"]).dt.days
    return rep


def rolling_forecast(d, cols, exclude_covid, change=False):
    """Expanding-window OLS; forecast each quarter from earlier quarters only.
    level:  y = a + b * signal
    change: y - last quarter's y = a + b * (signal - last quarter's signal), i.e. the simple
            forecast moved by the change in the signal."""
    d = d.copy()
    if change:
        for c in cols:
            d[c + "_chg"] = d[c] - d[c].shift(1)
        cols = [c + "_chg" for c in cols]
        d["target"] = d["y"] - d["naive"]
    else:
        d["target"] = d["y"]
    d = d.dropna(subset=["y", "naive"] + cols)
    if exclude_covid:
        d = d[~d["period_end"].dt.year.between(2020, 2023)]
    out = []
    for i in range(len(d)):
        train = d.iloc[:i]
        if len(train) < MIN_TRAIN + len(cols) - 1:
            continue
        X = np.column_stack([np.ones(len(train))] + [train[c] for c in cols])
        beta, *_ = np.linalg.lstsq(X, train["target"].values, rcond=None)
        row = d.iloc[i]
        f = beta[0] + sum(b * row[c] for b, c in zip(beta[1:], cols))
        if change:
            f += row["naive"]
        out.append({"q": d.index[i], "y": row["y"], "signal_fc": f, "naive": row["naive"]})
    return pd.DataFrame(out)


def score(fc):
    e_s = (fc["signal_fc"] - fc["y"]).abs()
    e_n = (fc["naive"] - fc["y"]).abs()
    diff = e_n - e_s  # positive = signal closer
    t = diff.mean() / (diff.std(ddof=1) / np.sqrt(len(diff))) if len(diff) > 2 else np.nan
    return len(fc), int((e_s < e_n).sum()), e_s.mean(), e_n.mean(), t


def main():
    sys.stdout.reconfigure(errors="replace")
    rep = load()
    rep = rep[rep["period_end"] >= "2014-12-31"]  # fiscal 2015 onward
    print("D.R. Horton quarters with YoY:", rep["y"].notna().sum(),
          rep.index[0], "to", rep.index[-1])
    print("Lennar released before D.R. Horton in every matched quarter:",
          bool((rep["lennar_days_before"].dropna() > 0).all()),
          "| days before: median", rep["lennar_days_before"].median(),
          "min", rep["lennar_days_before"].min(), "max", rep["lennar_days_before"].max())
    print("D.R. Horton release, days after quarter end: median",
          (rep["release_date"] - rep["period_end"]).dt.days.median(), "min",
          (rep["release_date"] - rep["period_end"]).dt.days.min(), "max",
          (rep["release_date"] - rep["period_end"]).dt.days.max())

    sigs = {"Redfin pending sales, US": ["redfin_us"],
            "Redfin pending sales, D.R. Horton states": ["redfin_states"],
            "Zillow new construction sales (2 months)": ["zillow_2m"],
            "Lennar new orders": ["lennar"],
            "Combined: Redfin US + Lennar": ["redfin_us", "lennar"],
            "Combined: Redfin US + Zillow + Lennar": ["redfin_us", "zillow_2m", "lennar"]}
    print("\nCorrelation of each signal with D.R. Horton YoY order growth (all quarters with both):")
    for c in ["redfin_us", "redfin_states", "zillow_2m", "lennar", "naive"]:
        d = rep.dropna(subset=["y", c])
        d2 = d[~d["period_end"].dt.year.between(2020, 2023)]
        print(f"  {c:15s} n={len(d):2d} r={d['y'].corr(d[c]):+.2f} | without 2020-23 n={len(d2):2d} "
              f"r={d2['y'].corr(d2[c]):+.2f}")

    allfc = {}
    for change in (False, True):
        print("\nRolling forecasts (expanding window, at least", MIN_TRAIN, "earlier quarters), model:",
              "CHANGE (simple forecast + change in signal)" if change else "LEVEL (growth on signal growth)")
        print(f"{'signal':45s} {'sample':16s} {'tested':>6s} {'wins':>5s} {'win%':>5s} "
              f"{'miss signal':>11s} {'miss simple':>11s} {'t':>6s}")
        for name, cols in sigs.items():
            for ex in (False, True):
                fc = rolling_forecast(rep, cols, ex, change)
                if fc.empty:
                    print(f"{name:45s} no testable quarters")
                    continue
                n, w, ms, mn, t = score(fc)
                allfc[(name, ex, change)] = fc
                lab = "without 2020-23" if ex else "all quarters"
                print(f"{name:45s} {lab:16s} {n:6d} {w:5d} {100 * w / n:5.0f} {ms:11.1f} {mn:11.1f}"
                      f" {t:6.2f}   from {fc['q'].iloc[0]}")

    print("\nPitfall check: quarters where resale pending sales fell but D.R. Horton orders rose (or the reverse):")
    d = rep.dropna(subset=["y", "redfin_us"])
    opp = d[np.sign(d["y"]) != np.sign(d["redfin_us"])]
    print(f"  {len(opp)} of {len(d)} quarters have opposite signs")
    for q, r in opp.iterrows():
        print(f"   {q}: D.R. Horton {r['y']:+6.1f}%  Redfin US pending {r['redfin_us']:+6.1f}%  "
              f"Lennar {r['lennar']:+6.1f}%")
    gap = (d["y"] - d["redfin_us"])
    print("  D.R. Horton growth minus resale growth, average by year:")
    print("  " + ", ".join(f"{y}: {v:+.0f}" for y, v in gap.groupby(d["period_end"].dt.year).mean().items()))

    cols = ["period_end", "release_date", "reported_value", "y", "naive", "redfin_us", "redfin_states",
            "zillow_2m", "lennar", "lennar_release"]
    rep[cols].to_csv(os.path.join(DATA, "panel.csv"))
    fc = pd.concat([f.assign(signal=k[0], without_2020_23=k[1], model="change" if k[2] else "level")
                    for k, f in allfc.items()])
    fc.to_csv(os.path.join(DATA, "forecasts.csv"), index=False)
    print("\nLast 6 quarters (YoY %):")
    print(rep[["y", "naive", "redfin_us", "redfin_states", "zillow_2m", "lennar"]].tail(6).round(1).to_string())


if __name__ == "__main__":
    main()
