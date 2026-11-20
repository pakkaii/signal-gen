"""CEZ: does Czech nuclear and lignite generation from Energy-Charts forecast
CEZ's reported quarterly generation (nuclear and total)?

Reads data/ec_public_power_cz_*.json, reported.csv and reported_nuclear.csv;
prints results.
"""
import glob
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MIN_TRAIN = 8
WANT = {"Nuclear": "nuclear", "Fossil brown coal / lignite": "lignite"}


def load_signal():
    parts = []
    for fn in sorted(glob.glob(os.path.join(DATA, "ec_public_power_cz_*.json"))):
        d = json.load(open(fn, encoding="utf-8"))
        t = pd.to_datetime(d["unix_seconds"], unit="s", utc=True).tz_convert("Europe/Prague")
        df = pd.DataFrame({WANT[p["name"]]: p["data"] for p in d["production_types"] if p["name"] in WANT}, index=t)
        parts.append(df)
    df = pd.concat(parts)
    df = df[~df.index.duplicated()].sort_index()
    step_h = pd.Series(df.index.to_series().diff().dt.total_seconds().div(3600).values, index=df.index).bfill()
    q = df.index.tz_localize(None).to_period("Q")
    energy = df.astype(float).mul(step_h, axis=0) / 1e6  # MW x h -> TWh
    out = energy.groupby(q).sum(min_count=1)
    out["missing_share"] = df.isna().any(axis=1).groupby(q).mean()
    out["last_point"] = df.index.to_series().groupby(q).max()
    out.index = out.index.to_timestamp(how="end").normalize()
    return out


def load_reported(name):
    r = pd.read_csv(os.path.join(HERE, name), parse_dates=["period_end", "release_date"])
    return r.set_index("period_end")["reported_value"].astype(float), r.set_index("period_end")["release_date"]


def backtest(X, y, label, excl=False, window=None):
    """Expanding-window OLS of y on X (levels). Simple forecast: same y/y growth as last quarter."""
    df = pd.concat([X, y.rename("y")], axis=1)
    df["simple"] = df.y.shift(4) * df.y.shift(1) / df.y.shift(5)
    df = df.dropna()
    if excl:
        df = df[(df.index.year < 2020) | (df.index.year > 2023)]
    cols = list(X.columns)
    out = []
    for i in range(MIN_TRAIN, len(df)):
        tr = df.iloc[:i] if window is None else df.iloc[max(0, i - window):i]
        A = np.column_stack([np.ones(len(tr))] + [tr[c] for c in cols])
        coef = np.linalg.lstsq(A, tr.y, rcond=None)[0]
        row = df.iloc[i]
        f = coef[0] + sum(coef[j + 1] * row[c] for j, c in enumerate(cols))
        out.append((df.index[i], row.y, f, row.simple))
    res = pd.DataFrame(out, columns=["period", "actual", "fit", "simple"]).set_index("period")
    ef, es = (res.fit - res.actual).abs(), (res.simple - res.actual).abs()
    print(f"  {label}: tested {len(res)} quarters ({res.index[0].date()} to {res.index[-1].date()}); "
          f"signal won {int((ef < es).sum())} ({(ef < es).mean():.0%}); "
          f"avg miss signal {ef.mean():.3f} TWh, simple {es.mean():.3f} TWh; "
          f"avg miss as % of figure: {(ef / res.actual).mean():.1%} vs {(es / res.actual).mean():.1%}")
    return res


def yoy_corr(x, y, excl=False):
    d = pd.DataFrame({"x": x.diff(4), "y": y.diff(4)}).dropna()
    if excl:
        d = d[(d.index.year < 2020) | (d.index.year > 2023)]
    return d.x.corr(d.y), len(d)


def main():
    sig = load_signal()
    tot, rel = load_reported("reported.csv")
    nuc, _ = load_reported("reported_nuclear.csv")
    sig = sig.loc[sig.index <= tot.index.max()]
    print("Energy-Charts quarters:", len(sig), sig.index[0].date(), "to", sig.index[-1].date(),
          "| max share of time steps with a missing value:", f"{sig.missing_share.max():.2%}")
    tab = pd.DataFrame({"cez_total": tot, "cez_nuclear": nuc, "ec_nuclear": sig.nuclear,
                        "ec_lignite": sig.lignite})
    tab["nuc_ratio"] = tab.cez_nuclear / tab.ec_nuclear
    tab["days_to_release"] = (rel - tab.index).dt.days
    print(tab.round(3).to_string())
    print(f"\nCEZ nuclear / Energy-Charts nuclear: mean {tab.nuc_ratio.mean():.3f}, "
          f"min {tab.nuc_ratio.min():.3f}, max {tab.nuc_ratio.max():.3f}")

    for excl in (False, True):
        tag = "excluding 2020-2023" if excl else "all periods"
        print(f"\n=== {tag} ===")
        print("Nuclear: CEZ nuclear on Energy-Charts nuclear")
        backtest(sig[["nuclear"]], nuc, tag, excl)
        c, n = yoy_corr(sig.nuclear, nuc, excl)
        print(f"  corr of year-on-year change (signal vs figure): {c:.2f} over {n} quarters")
        print("Total: CEZ total on Energy-Charts nuclear and lignite")
        backtest(sig[["nuclear", "lignite"]], tot, tag, excl)
        backtest(sig[["nuclear", "lignite"]], tot, tag + ", rolling 8-quarter fit", excl, window=8)
        c, n = yoy_corr(sig.nuclear + sig.lignite, tot, excl)
        print(f"  corr of year-on-year change (nuclear+lignite vs total): {c:.2f} over {n} quarters")

    d = tab.days_to_release.dropna()
    print(f"\nLead: CEZ releases {d.min():.0f} to {d.max():.0f} days after quarter end (median {d.median():.0f}); "
          f"Energy-Charts data last point for latest quarter: {sig.last_point.iloc[-1]}")
    q4 = tab[tab.index.month == 12].days_to_release
    print(f"Q4 (full-year) release: median {q4.median():.0f} days after year end")


if __name__ == "__main__":
    main()

