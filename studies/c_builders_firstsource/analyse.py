"""Do US single-family housing starts forecast Builders FirstSource net sales growth?

Reads reported.csv, data/sales_split.csv, data/vintages/ (starts as published the day
before each company release) and data/starts_release_dates.csv, and prints results.
"""
import csv
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MIN_TRAIN = 8
# quarters whose year-on-year change is dominated by a merger (ProBuild closed 31 Jul 2015; BMC closed 1 Jan 2021)
MERGER_Q = [pd.Period(q, "Q") for q in ["2015Q3", "2015Q4", "2016Q1", "2016Q2", "2021Q1", "2021Q2", "2021Q3", "2021Q4"]]


def load_figure():
    rows = list(csv.DictReader(open(os.path.join(HERE, "reported.csv"), encoding="utf-8")))
    df = pd.DataFrame([{"q": pd.Period(r["period_end"], "Q"), "sales": float(r["reported_value"]),
                        "prior": float(r["note"].rsplit(":", 1)[1]), "release": pd.Timestamp(r["release_date"])}
                       for r in rows]).set_index("q").sort_index()
    df["fig"] = 100 * (df["sales"] / df["prior"] - 1)
    sp = pd.read_csv(os.path.join(DATA, "sales_split.csv"))
    sp["q"] = sp["period_end"].map(lambda s: pd.Period(s, "Q"))
    df = df.join(sp.set_index("q")[["core_organic", "acquisitions", "commodity"]])
    return df


def quarter_yoy(series, q):
    months = pd.period_range(q.start_time, q.end_time, freq="M")
    now = [series.get(m.to_timestamp()) for m in months]
    ago = [series.get((m - 12).to_timestamp()) for m in months]
    if any(pd.isna(v) for v in now + ago):
        return np.nan
    return 100 * (sum(now) / sum(ago) - 1)


def load_signal(fig):
    comp = pd.read_csv(os.path.join(DATA, "starts_complete.csv"))
    comp = dict(zip(comp["quarter"], pd.to_datetime(comp["first_release_with_last_month"])))
    final = pd.read_csv(os.path.join(DATA, "HOUST1FNSA.csv"), parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
    out = {}
    for q, r in fig.iterrows():
        v = (r["release"] - pd.Timedelta(days=1)).date().isoformat()
        vin = pd.read_csv(os.path.join(DATA, "vintages", f"HOUST1FNSA_{v}.csv"), parse_dates=["observation_date"], na_values=".")
        vin = vin.set_index("observation_date").iloc[:, 0]
        # first starts release that contains the quarter's last month (see get_data.starts_complete)
        complete = comp[str(q)]
        out[q] = {"sig": quarter_yoy(vin, q), "sig_lag": quarter_yoy(vin, q - 1),
                  "sig_final": quarter_yoy(final, q), "starts_complete": complete}
    return pd.DataFrame(out).T


def evaluate(df, col, target="fig", drop=lambda q: False):
    d = df[[not drop(q) for q in df.index]].dropna(subset=[col, target])
    res = []
    for i, q in enumerate(d.index):
        prev = q - 1
        if prev not in d.index:  # simple forecast needs last quarter's value (and that quarter not dropped)
            continue
        train = d.iloc[:i]
        train = train[train["release"] < d.loc[q, "release"]]
        if len(train) < MIN_TRAIN:
            continue
        b, a = np.polyfit(train[col].astype(float), train[target].astype(float), 1)
        res.append({"q": str(q), "actual": d.loc[q, target], "signal": d.loc[q, col],
                    "signal_fc": a + b * d.loc[q, col], "naive_fc": d.loc[prev, target]})
    r = pd.DataFrame(res)
    r["err_sig"] = (r["signal_fc"] - r["actual"]).abs()
    r["err_naive"] = (r["naive_fc"] - r["actual"]).abs()
    return r


def line(r, label):
    wins = int((r["err_sig"] < r["err_naive"]).sum())
    corr = np.corrcoef(r["signal"].astype(float), r["actual"].astype(float))[0, 1]
    print(f"  {label}: {len(r)} quarters ({r['q'].iloc[0]} to {r['q'].iloc[-1]}); signal closer in {wins} "
          f"({100 * wins / len(r):.0f}%); average miss signal {r['err_sig'].mean():.1f} pp vs simple "
          f"{r['err_naive'].mean():.1f} pp; median miss {r['err_sig'].median():.1f} vs {r['err_naive'].median():.1f}; "
          f"correlation {corr:.2f}")


def main():
    fig = load_figure()
    df = fig.join(load_signal(fig))
    for c in ("sig", "sig_lag", "sig_final"):
        df[c] = df[c].astype(float)
    df["lead_days"] = (df["release"] - pd.to_datetime(df["starts_complete"])).dt.days
    show = df[["sales", "prior", "fig", "core_organic", "acquisitions", "commodity", "sig", "sig_lag", "sig_final",
               "starts_complete", "release", "lead_days"]].copy()
    show["starts_complete"] = pd.to_datetime(show["starts_complete"]).dt.date
    show["release"] = show["release"].dt.date
    print(show.round(1).to_string())
    print()
    print(f"Lead (days from the quarter's last starts release to BLDR's release): min {df['lead_days'].min()}, "
          f"median {df['lead_days'].median():.0f}, max {df['lead_days'].max()}; "
          f"signal missing at release in {df['sig'].isna().sum()} quarters")
    print(f"Revision check: mean absolute gap between first-release and latest quarter YoY starts "
          f"{(df['sig'] - df['sig_final']).abs().mean():.1f} pp")
    print()
    covid = lambda q: 2020 <= q.year <= 2023
    merger = lambda q: q in MERGER_Q
    for col, name in (("sig", "Starts same quarter"), ("sig_lag", "Starts one quarter earlier")):
        print(name + " (headline net sales YoY):")
        line(evaluate(df, col), "All quarters")
        line(evaluate(df, col, drop=covid), "Without 2020-2023")
        line(evaluate(df, col, drop=merger), "Without the 8 merger quarters")
        line(evaluate(df, col, drop=lambda q: covid(q) or merger(q)), "Without 2020-2023 and merger quarters")
        print()

    # How much do acquisitions and lumber explain? Company's own split, 2020Q1 onward.
    s = df.dropna(subset=["core_organic"]).copy()
    s["non_volume"] = s["fig"] - s["core_organic"]  # acquisitions (incl. BMC), commodity prices, selling days
    print("Company split, 2020Q1 onward (pp of YoY growth):")
    print(s[["fig", "core_organic", "acquisitions", "commodity", "non_volume", "sig", "sig_lag"]].round(1).to_string())
    print(f"  Average size of the non-volume part (headline minus core organic): {s['non_volume'].abs().mean():.1f} pp; "
          f"of which commodity {s['commodity'].abs().mean():.1f} pp and reported acquisitions (excl. BMC) "
          f"{s['acquisitions'].abs().mean():.1f} pp")
    s2 = s.dropna(subset=["sig"])
    print(f"  Correlation with starts (same quarter): headline {np.corrcoef(s2['sig'], s2['fig'])[0, 1]:.2f}, "
          f"core organic {np.corrcoef(s2['sig'], s2['core_organic'])[0, 1]:.2f}; "
          f"starts one quarter earlier: headline {np.corrcoef(s['sig_lag'], s['fig'])[0, 1]:.2f}, "
          f"core organic {np.corrcoef(s['sig_lag'], s['core_organic'])[0, 1]:.2f}")
    for col, name in (("sig", "same quarter"), ("sig_lag", "one quarter earlier")):
        rc = evaluate(s, col, target="core_organic")
        rh = evaluate(s, col, target="fig")
        rh = rh[rh["q"].isin(rc["q"])]
        print(f" Starts {name}:")
        line(rh, "Headline growth, same test quarters")
        line(rc, "Core organic growth")
    # signal forecast misses on the headline over the whole history vs the non-volume part
    r_all = evaluate(df, "sig")
    r_all["q"] = r_all["q"].map(lambda x: pd.Period(x, "Q"))
    m = r_all.set_index("q").join(s["non_volume"]).dropna()
    if len(m) > 2:
        err = m["actual"] - m["signal_fc"]
        print(f"  Same-quarter headline model, {len(m)} quarters with a split: correlation of its miss with the "
              f"non-volume part {np.corrcoef(err, m['non_volume'])[0, 1]:.2f}; "
              f"miss {err.abs().mean():.1f} pp vs non-volume part {m['non_volume'].abs().mean():.1f} pp")
    evaluate(df, "sig").to_csv(os.path.join(DATA, "forecasts_same_quarter.csv"), index=False)
    evaluate(df, "sig_lag").to_csv(os.path.join(DATA, "forecasts_lagged.csv"), index=False)


if __name__ == "__main__":
    main()
