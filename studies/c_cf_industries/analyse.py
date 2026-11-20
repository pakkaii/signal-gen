"""CF Industries: does the World Bank Pink Sheet urea price forecast CF's
reported average selling price per ton of urea (and UAN)?

Reads data/CMO-Historical-Data-Monthly.xlsx, reported.csv, reported_uan.csv
and detail.csv (written by build_reported.py from CF's releases).
"""
import pathlib
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
MIN_TRAIN = 8


def pink():
    d = pd.read_excel(DATA / "CMO-Historical-Data-Monthly.xlsx", "Monthly Prices", header=None)
    updated = d.iloc[3, 0]
    hdr = [str(h).strip() for h in d.iloc[4]]
    body = d.iloc[6:].copy()
    body.columns = ["month"] + hdr[1:]
    body = body[body["month"].astype(str).str.match(r"^\d{4}M\d{2}$")]
    idx = pd.to_datetime(body["month"].str.replace("M", "-") + "-01")
    out = pd.DataFrame({"urea": pd.to_numeric(body["Urea"], errors="coerce").values,
                        "gas": pd.to_numeric(body["Natural gas, US"], errors="coerce").values},
                       index=idx)
    return out, updated


def quarterly(m):
    q = m.resample("QE").agg(["mean", "count"])
    full = q[("urea", "count")] == 3
    res = pd.DataFrame({"urea": q[("urea", "mean")], "gas": q[("gas", "mean")]})[full]
    res.index = res.index.strftime("%Y-%m-%d")
    return res


def backtest(y, x, mask=None):
    """Change model on logs: dlog(y) = a + b*dlog(x), fitted on earlier quarters
    only. Simple forecasts: same as last quarter; same year-on-year change as
    last quarter. x is a DataFrame (one or more signal columns, already in
    log-change form)."""
    df = pd.concat([np.log(y).rename("ly"), x], axis=1)
    df["dly"] = df["ly"].diff()
    df["ly_prev"] = df["ly"].shift(1)
    df["yoy_prev"] = df["ly"].shift(1) - df["ly"].shift(5)
    df["ly_4"] = df["ly"].shift(4)
    df = df.dropna()
    if mask is not None:
        df = df[mask.reindex(df.index).fillna(False)]
    cols = list(x.columns)
    rows = []
    for i in range(MIN_TRAIN, len(df)):
        tr = df.iloc[:i]
        X = np.column_stack([np.ones(len(tr))] + [tr[c] for c in cols])
        beta = np.linalg.lstsq(X, tr["dly"], rcond=None)[0]
        t = df.iloc[i]
        pred = beta[0] + sum(beta[j + 1] * t[c] for j, c in enumerate(cols))
        rows.append({"q": df.index[i], "actual": np.exp(t["ly"]),
                     "naive": np.exp(t["ly_prev"]),
                     "seasonal": np.exp(t["ly_4"] + t["yoy_prev"]),
                     "signal": np.exp(t["ly_prev"] + pred),
                     "dx": t[cols[0]], "dy": t["dly"]})
    return pd.DataFrame(rows).set_index("q")


def summary(bt, label):
    e = {k: (bt[k] - bt["actual"]).abs() for k in ["signal", "naive", "seasonal"]}
    w1 = int((e["signal"] < e["naive"]).sum())
    w2 = int((e["signal"] < e["seasonal"]).sum())
    corr = np.corrcoef(bt["dx"], bt["dy"])[0, 1]
    print(f"{label:46s} n={len(bt):2d} wins vs last-q={w1:2d} ({w1/len(bt):4.0%}) "
          f"vs seasonal={w2:2d}  miss: signal={e['signal'].mean():5.1f} "
          f"last-q={e['naive'].mean():5.1f} seasonal={e['seasonal'].mean():5.1f}  corr={corr:5.2f}")


def main():
    m, updated = pink()
    print("Pink Sheet:", updated, "| last month with urea:", m["urea"].dropna().index.max().date())
    q = quarterly(m)
    urea = pd.read_csv(HERE / "reported.csv").set_index("period_end")["reported_value"]
    uan = pd.read_csv(HERE / "reported_uan.csv").set_index("period_end")["reported_value"]
    det = pd.read_csv(HERE / "detail.csv").set_index("period_end")

    dl = np.log(q).diff()
    sig = pd.DataFrame({
        "same_q": dl["urea"],
        "prev_q": dl["urea"].shift(1),
        "gas_same_q": dl["gas"],
    })
    table = pd.DataFrame({"cf_urea": urea, "cf_uan": uan, "pink_urea_$mt": q["urea"].round(1),
                          "henry_hub": q["gas"].round(2)}).dropna(subset=["cf_urea"])
    print(table.to_string())
    table.to_csv(HERE / "signal_by_quarter.csv")

    ex = pd.Series(~urea.index.str[:4].isin(["2020", "2021", "2022", "2023"]), index=urea.index)
    for fig, y in [("UREA", urea), ("UAN", uan)]:
        print(f"\n=== CF {fig} average selling price: Pink Sheet urea change model ===")
        for name, cols in [("same quarter", ["same_q"]), ("one-quarter delay", ["prev_q"]),
                           ("same + delay together", ["same_q", "prev_q"]),
                           ("same quarter + US gas", ["same_q", "gas_same_q"])]:
            bt = backtest(y, sig[cols])
            summary(bt, f"{name}, all")
            if fig == "UREA" and len(cols) == 1:
                bt.round(1).to_csv(HERE / f"backtest_urea_{cols[0]}.csv")
            summary(backtest(y, sig[cols], ex), f"{name}, without 2020-2023")

    print("\n=== Gas cost check ===")
    d = pd.DataFrame({"dASP": np.log(urea).diff(), "dgas": dl["gas"], "durea": dl["urea"]}).dropna()
    print("corr(change in Henry Hub, change in CF urea price):", round(d["dgas"].corr(d["dASP"]), 2))
    # Spread: urea price less gas cost at about 22 mmBtu per metric ton of urea
    # (a rough industry rule of thumb, used only to show direction).
    spread = q["urea"] - 22 * q["gas"]
    g = pd.DataFrame({"dgm": det["urea_gm"].diff(), "dspread": spread.diff()}).dropna()
    print("corr(change in urea-minus-gas spread, change in CF urea gross margin/ton):",
          round(g["dgm"].corr(g["dspread"]), 2), "n =", len(g))

    print("\n=== Lead ===")
    rd = pd.to_datetime(det["release_date"]) - pd.to_datetime(det.index)
    print("CF release, days after quarter end: median", rd.dt.days.median(),
          "min", rd.dt.days.min(), "max", rd.dt.days.max())


if __name__ == "__main__":
    main()
