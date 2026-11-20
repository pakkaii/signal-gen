"""Does the US CPI for car and truck rental forecast Avis Americas revenue per day?

Reads data/CUUR0000SETA04.csv (CPI, not seasonally adjusted), data/cpi_release_dates.csv
and reported.csv, and prints the comparison with the simple forecast.
"""
import csv
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MIN_TRAIN = 8


def load_figure():
    rows = list(csv.DictReader(open(os.path.join(HERE, "reported.csv"), encoding="utf-8")))
    out = []
    for r in rows:
        prior = float(r["note"].rsplit(":", 1)[1])
        out.append({"q": pd.Period(r["period_end"], "Q"), "rpd": float(r["reported_value"]),
                    "prior": prior, "release": pd.Timestamp(r["release_date"])})
    df = pd.DataFrame(out).set_index("q").sort_index()
    df["fig"] = 100 * (df["rpd"] / df["prior"] - 1)  # year-on-year %, both values from the same release
    return df


def load_signal():
    cpi = pd.read_csv(os.path.join(DATA, "CUUR0000SETA04.csv"), na_values="-")
    cpi["date"] = pd.to_datetime(cpi["date"])
    cpi = cpi.set_index("date")["value"]
    rel = pd.to_datetime(pd.read_csv(os.path.join(DATA, "cpi_release_dates.csv"))["release_date"]).sort_values()
    out = {}
    for q in pd.period_range("2015Q1", "2026Q3", freq="Q"):
        months = pd.period_range(q.start_time, q.end_time, freq="M")
        now = [cpi.get(m.to_timestamp()) for m in months]
        ago = [cpi.get((m - 12).to_timestamp()) for m in months]
        pairs = [(a, b) for a, b in zip(now, ago) if pd.notna(a) and pd.notna(b)]
        sig = 100 * (np.mean([a for a, _ in pairs]) / np.mean([b for _, b in pairs]) - 1)
        # date the quarter's last month of CPI was published: first CPI release after quarter end
        complete = rel[rel > q.end_time].iloc[0]
        out[q] = {"sig": sig, "months_used": len(pairs), "sig_complete": complete}
    return pd.DataFrame(out).T


def evaluate(df, exclude_covid):
    d = df.copy()
    if exclude_covid:
        d = d[~((d.index.year >= 2020) & (d.index.year <= 2023))]
    res = []
    idx = list(d.index)
    for i, q in enumerate(idx):
        # simple forecast: same year-on-year growth as the previous reported quarter
        prev_q = q - 1
        if prev_q not in df.index:
            continue
        if exclude_covid and 2020 <= prev_q.year <= 2023:
            continue
        naive = df.loc[prev_q, "fig"]
        train = d.iloc[:i]
        train = train[train["release"] < d.loc[q, "release"]]
        if len(train) < MIN_TRAIN:
            continue
        b, a = np.polyfit(train["sig"].astype(float), train["fig"].astype(float), 1)
        fc = a + b * d.loc[q, "sig"]
        res.append({"q": str(q), "actual": d.loc[q, "fig"], "signal": d.loc[q, "sig"], "signal_fc": fc,
                    "naive_fc": naive, "slope": b})
    r = pd.DataFrame(res)
    r["err_sig"] = (r["signal_fc"] - r["actual"]).abs()
    r["err_naive"] = (r["naive_fc"] - r["actual"]).abs()
    return r


def summary(r, label):
    wins = int((r["err_sig"] < r["err_naive"]).sum())
    corr = np.corrcoef(r["signal"].astype(float), r["actual"].astype(float))[0, 1]
    print(f"{label}: tested {len(r)} quarters ({r['q'].iloc[0]} to {r['q'].iloc[-1]}); "
          f"signal closer in {wins} ({100 * wins / len(r):.0f}%); "
          f"average miss signal {r['err_sig'].mean():.2f} pp vs simple {r['err_naive'].mean():.2f} pp; "
          f"correlation (signal YoY vs figure YoY, tested quarters) {corr:.2f}")


def main():
    fig = load_figure()
    sig = load_signal()
    df = fig.join(sig, how="inner")
    df["sig"] = df["sig"].astype(float)

    print("Quarter-by-quarter (YoY %, figure from release; signal = CPI car and truck rental, NSA, quarter average):")
    show = df[["rpd", "prior", "fig", "sig", "months_used", "sig_complete", "release"]].copy()
    show["lead_days"] = (show["release"] - pd.to_datetime(show["sig_complete"])).dt.days
    print(show.round(2).to_string())
    print()
    print("Lead: days from the quarter's last CPI release to Avis's release: "
          f"min {show['lead_days'].min()}, median {show['lead_days'].median():.0f}, max {show['lead_days'].max()}")
    print(f"Quarters where CPI was complete before the release: {(show['lead_days'] > 0).sum()} of {len(show)}")
    print()
    c_all = np.corrcoef(df["sig"], df["fig"])[0, 1]
    ex = df[~((df.index.year >= 2020) & (df.index.year <= 2023))]
    c_ex = np.corrcoef(ex["sig"], ex["fig"])[0, 1]
    print(f"Correlation over all {len(df)} quarters: {c_all:.2f}; without 2020-2023 ({len(ex)} quarters): {c_ex:.2f}")
    print()
    for excl in (False, True):
        r = evaluate(df, excl)
        summary(r, "Without 2020-2023" if excl else "All quarters")
        if not excl:
            r_all = r
    print()
    print("Rolling forecasts, all quarters:")
    print(r_all.round(2).to_string(index=False))
    r_all.to_csv(os.path.join(DATA, "forecasts.csv"), index=False)


if __name__ == "__main__":
    main()
