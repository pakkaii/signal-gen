"""PBF Energy: do EIA regional crack spreads forecast the reported gross
refining margin per barrel?

Reads data/*.xls (EIA daily spot prices), reported.csv and regional.csv
(both written by build_reported.py from PBF's releases) and prints results.
"""
import pathlib
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
MIN_TRAIN = 8          # quarters of history before the first forecast
REGIONS = ["east", "midcon", "gulf", "west"]


def eia(sid):
    d = pd.read_excel(DATA / f"{sid}d.xls", sheet_name="Data 1", skiprows=2)
    d.columns = ["date", "v"]
    return d.dropna().set_index("date")["v"]


def cracks():
    brent, wti = eia("RBRTE"), eia("RWTC")
    nyg, nyd = eia("EER_EPMRU_PF4_Y35NY_DPG"), eia("EER_EPD2DXL0_PF4_Y35NY_DPG")
    gcg, gcd = eia("EER_EPMRU_PF4_RGC_DPG"), eia("EER_EPD2DXL0_PF4_RGC_DPG")
    lag, lad = eia("EER_EPMRR_PF4_Y05LA_DPG"), eia("EER_EPD2DC_PF4_Y05LA_DPG")
    daily = pd.DataFrame({
        # $/gal x 42 = $/bbl
        "east": 42 * (nyg + nyd) / 2 - brent,          # NY Harbor 2-1-1 vs Brent
        "midcon": 42 * (gcg + gcd) / 2 - wti,          # Gulf Coast 2-1-1 vs WTI (no Chicago spot)
        "gulf": 42 * (gcg + gcd) / 2 - brent,          # Gulf Coast 2-1-1 vs Brent (LLS proxy)
        "west": 42 * (2 * lag + lad) / 3 - brent,      # LA 3-2-1 (CARBOB, CARB diesel) vs Brent
    })
    last_day = daily.dropna().index.max()
    q = daily.resample("QE").mean()
    days = daily.dropna().resample("QE").size()
    q.index = q.index.strftime("%Y-%m-%d")
    return q, days, last_day


def backtest(m, s, mask=None, ds=None):
    """Change model: dm = a + b*ds, fitted on earlier quarters only.
    Simple forecast: same as last quarter. Returns a per-quarter frame.
    ds can be given directly (for the throughput-weighted signal, where the
    change is taken with the same weights in both quarters)."""
    df = pd.DataFrame({"m": m, "s": s})
    df["dm"] = df["m"].diff()
    df["ds"] = df["s"].diff() if ds is None else ds
    df = df.dropna(subset=["m", "dm", "ds"])
    if mask is not None:
        df = df[mask.reindex(df.index).fillna(False)]
    rows = []
    for i in range(MIN_TRAIN, len(df)):
        tr = df.iloc[:i]
        b, a = np.polyfit(tr["ds"], tr["dm"], 1)
        t = df.iloc[i]
        prev = t["m"] - t["dm"]
        rows.append({"q": df.index[i], "actual": t["m"], "naive": prev,
                     "signal": prev + a + b * t["ds"], "ds": t["ds"], "dm": t["dm"]})
    return pd.DataFrame(rows).set_index("q")


def summary(bt, label):
    e_sig = (bt["signal"] - bt["actual"]).abs()
    e_nai = (bt["naive"] - bt["actual"]).abs()
    wins = int((e_sig < e_nai).sum())
    corr = np.corrcoef(bt["ds"], bt["dm"])[0, 1]
    print(f"{label:44s} n={len(bt):2d} wins={wins:2d} ({wins/len(bt):4.0%})  "
          f"miss signal={e_sig.mean():5.2f}  miss simple={e_nai.mean():5.2f}  corr={corr:5.2f}  "
          f"{bt.index[0]}..{bt.index[-1]}")
    return wins, len(bt), e_sig.mean(), e_nai.mean(), corr


def main():
    q, days, last_day = cracks()
    rep = pd.read_csv(HERE / "regional.csv").set_index("period_end")
    rep = rep[rep.index >= "2014-12-31"]
    q = q.reindex(rep.index)

    # Weights: previous quarter's reported throughput per region (public before
    # the quarter's signal is used). Regions PBF did not yet own get zero.
    bpd = rep[[f"bpd_{r}" for r in REGIONS]].fillna(0)
    bpd.columns = REGIONS
    w = bpd.shift(1)
    w = w.div(w.sum(axis=1), axis=0)
    weighted = (q[REGIONS] * w).sum(axis=1).where(w.notna().all(axis=1))
    # Change in the weighted crack, using last quarter's weights for both
    # quarters, so buying a refinery does not show up as a crack change.
    d_weighted = (q[REGIONS].diff() * w).sum(axis=1, min_count=1).where(w.notna().all(axis=1))
    simple_avg = q[REGIONS].mean(axis=1)

    out = pd.DataFrame({"grm_total": rep["grm_total"], "crack_weighted": weighted,
                        "crack_simple_avg": simple_avg, **{f"crack_{r}": q[r] for r in REGIONS}})
    out.round(2).to_csv(HERE / "signal_by_quarter.csv")
    print("EIA prices run to", last_day.date())
    print("\nQuarterly averages ($/bbl): reported margin and crack spreads")
    print(out.round(2).to_string())

    ex = pd.Series(~out.index.str[:4].isin(["2020", "2021", "2022", "2023"]), index=out.index)

    print("\n=== Company total: change model vs 'same as last quarter' ===")
    for name in ["crack_weighted", "crack_simple_avg"]:
        dsx = d_weighted if name == "crack_weighted" else None
        bt = backtest(out["grm_total"], out[name], ds=dsx)
        summary(bt, f"{name}, all quarters")
        bt.round(2).to_csv(HERE / f"backtest_{name}.csv")
        summary(backtest(out["grm_total"], out[name], ex, ds=dsx), f"{name}, without 2020-2023")

    print("\n=== Level check: margin as a share of the weighted crack ===")
    ratio = out["grm_total"] / out["crack_weighted"]
    print(ratio.groupby(out.index.str[:4]).mean().round(2).to_string())

    print("\n=== By region: regional margin vs its own crack ===")
    for r in REGIONS:
        m = rep[f"grm_{r}"]
        summary(backtest(m, q[r]), f"{r}, all quarters")
        summary(backtest(m, q[r], ex), f"{r}, without 2020-2023")

    print("\n=== Lead: days from quarter end to PBF's release ===")
    rd = pd.to_datetime(rep["release_date"]) - pd.to_datetime(rep.index)
    print("median", rd.dt.days.median(), "min", rd.dt.days.min(), "max", rd.dt.days.max())
    print("trading days with all prices per quarter (last 4):", days.tail(4).to_dict())


if __name__ == "__main__":
    main()
