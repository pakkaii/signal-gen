"""Sigma Lithium test: do Brazil's customs export tonnes forecast Sigma's quarterly tonnes sold?

Reads data/comex_lithium_port_*.json (from get_data.py), reported.csv and interim_disclosures.csv
(from build_reported.py) and prints every table used in results.md.

Signal: monthly exports from Minas Gerais through the Port of Vitoria under NCM 25309010
(espodumenio, spodumene) plus 28252010 (oxido de litio, the code Sigma's cargo used in 2025),
summed by calendar quarter. NCM 25309090 (other mineral matter) at Vitoria is Sigma's low-grade
by-products/fines and is shown separately, not in the signal.

Forecasts of the quarter's tonnes sold (levels, not growth), quarters 2023Q4 to 2026Q3:
  S  "same tonnes as last quarter" (the simple forecast)
  A  export tonnes for the quarter, taken as sales
  B  exports x last quarter's ratio of sales to exports (latest quarter with exports > 0)
  P  (benchmark, not a signal) the sum of concentrate tonnes Sigma itself announced as loaded,
     shipped or sold in press releases public by 7 days after quarter end
"""
import csv
import glob
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
CONC = ["25309010", "28252010"]
FINES = ["25309090"]
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
pd.set_option("display.max_rows", 200)


def load_comex():
    rows = []
    for f in sorted(glob.glob(os.path.join(DATA, "comex_lithium_port_*.json"))):
        for r in json.load(open(f, encoding="utf-8"))["data"]["list"]:
            rows.append({"month": f"{r['year']}-{r['monthNumber']}", "state": r["state"],
                         "urf": r["urf"], "ncm": r["coNcm"], "t": float(r["metricKG"]) / 1000,
                         "fob": float(r["metricFOB"])})
    d = pd.DataFrame(rows)
    d["q"] = pd.PeriodIndex(d["month"], freq="M").asfreq("Q").astype(str)
    return d


def port_group(u):
    for k, name in (("VITORIA", "Vitoria"), ("SANTOS", "Santos"), ("ILHEUS", "Ilheus")):
        if k in u:
            return name
    return "Other ports"


def score(df, fc, cut):
    x = df.loc[cut]
    m_f = (x[fc] - x["reported"]).abs()
    m_s = (x["S"] - x["reported"]).abs()
    return len(x), int((m_f < m_s).sum()), m_f.mean(), m_s.mean()


def main():
    d = load_comex()
    mg = d[d.state == "Minas Gerais"].copy()
    mg["port"] = mg["urf"].map(port_group)
    vit = mg[mg.port == "Vitoria"]

    print("=== 1. Monthly Minas Gerais exports through Vitoria, tonnes (2023 on) ===")
    m = vit[vit.month >= "2023-01"].pivot_table(index="month", columns="ncm", values="t",
                                                   aggfunc="sum").fillna(0)
    m["signal (25309010+28252010)"] = m.reindex(columns=CONC, fill_value=0).sum(axis=1)
    print(m.round(0).astype(int).to_string())

    rep = pd.read_csv(os.path.join(HERE, "reported.csv"))
    rep["q"] = pd.PeriodIndex(pd.to_datetime(rep.period_end), freq="Q").astype(str)
    rep = rep.set_index("q")
    qs = list(rep.index)

    sig = vit[vit.ncm.isin(CONC)].groupby("q")["t"].sum().reindex(qs, fill_value=0)
    fines = vit[vit.ncm.isin(FINES)].groupby("q")["t"].sum().reindex(qs, fill_value=0)
    allp = mg[mg.ncm.isin(CONC)].groupby("q")["t"].sum().reindex(qs, fill_value=0)

    df = pd.DataFrame({"reported": rep.reported_value.astype(float), "exports": sig,
                       "fines_vitoria": fines, "all_MG_conc": allp})
    df["ratio"] = np.where(df.exports > 0, df.reported / df.exports.replace(0, np.nan), np.nan)
    df["S"] = df.reported.shift(1)
    df["A"] = df.exports
    last_ratio = df["ratio"].shift(1).ffill()
    df["B"] = df.exports * last_ratio

    # company's own interim announcements
    it = pd.read_csv(os.path.join(HERE, "interim_disclosures.csv"))
    it = it[it.concentrate_tonnes.notna()]
    qend = pd.PeriodIndex(it.quarter, freq="Q").end_time.normalize()
    it = it[pd.to_datetime(it.date_public) <= qend + pd.Timedelta(days=7)]
    df["P"] = it.groupby("quarter")["concentrate_tonnes"].sum().reindex(qs)

    # publication timing: Comex months observed out on the 4th to 7th of the next month;
    # the quarter's signal is taken as complete on day 8 after quarter end
    qe = pd.PeriodIndex(qs, freq="Q").end_time.normalize()
    df["signal_complete"] = (qe + pd.Timedelta(days=8)).strftime("%Y-%m-%d")
    df["release"] = rep.release_date
    df["lead_days"] = (pd.to_datetime(df.release).values - (qe + pd.Timedelta(days=8)).values).astype("timedelta64[D]").astype(int)

    print("\n=== 2. Quarterly table, tonnes ===")
    show = df[["reported", "exports", "fines_vitoria", "all_MG_conc", "ratio", "S", "A", "B", "P",
               "release", "lead_days"]].copy()
    for c in show.columns:
        if c not in ("ratio", "release"):
            show[c] = show[c].round(0)
    show["ratio"] = show["ratio"].round(2)
    print(show.to_string())

    test = df.index[1:]  # 2023Q4 .. 2026Q3
    cuts = {
        "All (2023Q4-2026Q3)": list(test),
        "Without 2020-23 (2024Q1 on)": [q for q in test if q >= "2024Q1"],
        "Same basis (2023Q4-2025Q4)": [q for q in test if q <= "2025Q4"],
        "Last 8 (2024Q4-2026Q3)": [q for q in test if q >= "2024Q4"],
        "2026 only (new basis, suspension)": [q for q in test if q >= "2026Q1"],
        "Normal running (2024Q1-2025Q3)": [q for q in test if "2024Q1" <= q <= "2025Q3"],
        "All except 2025Q4 and 2026Q1": [q for q in test if q not in ("2025Q4", "2026Q1")],
    }
    print("\n=== 3. Scores: quarters, wins against S, average miss (t) of forecast vs S ===")
    out = []
    for name, cut in cuts.items():
        for fc in ("A", "B"):
            n, w, mf, ms = score(df, fc, cut)
            out.append((name, fc, n, w, round(mf), round(ms)))
    print(pd.DataFrame(out, columns=["cut", "forecast", "n", "wins", "miss_fc", "miss_S"]).to_string(index=False))
    per = pd.DataFrame({"reported": df.reported, "S": df.S, "A": df.A,
                        "miss_A": (df.A - df.reported).abs(), "miss_S": (df.S - df.reported).abs(),
                        "miss_B": (df.B - df.reported).abs()}).loc[test]
    per["A_wins"] = per.miss_A < per.miss_S
    print("\nPer quarter:\n", per.round(0).to_string())
    nr = per.loc[cuts["Normal running (2024Q1-2025Q3)"]]
    print("  Normal running, average miss as %% of sales: A %.1f%%, S %.1f%%" % (
        100 * (nr.miss_A / nr.reported).mean(), 100 * (nr.miss_S / nr.reported).mean()))

    pq = [q for q in test if not np.isnan(df.loc[q, "P"])]
    print("\nCompany interim (P), quarters with announcements:", pq)
    for fc in ("P", "A", "B"):
        n, w, mf, ms = score(df, fc, pq)
        print(f"  {fc}: n={n} wins vs S={w} miss={mf:.0f} vs S {ms:.0f}")
    x = df.loc[pq]
    print("  A beats P in", int(((x.A - x.reported).abs() < (x.P - x.reported).abs()).sum()), "of", len(pq),
          "; P miss", round((x.P - x.reported).abs().mean()), "A miss", round((x.A - x.reported).abs().mean()))
    pq0 = [q for q in test if q not in pq]
    print("  Quarters with no shipment announcements:", pq0)

    print("\n=== 4. Correlation of quarter-on-quarter change, exports vs sales ===")
    ch = df[["reported", "exports"]].diff().dropna()
    for name, cut in (("all 12", list(test)), ("2024Q1 on", cuts["Without 2020-23 (2024Q1 on)"]),
                      ("same basis", cuts["Same basis (2023Q4-2025Q4)"])):
        c = ch.loc[cut]
        print(f"  {name}: r = {np.corrcoef(c.reported, c.exports)[0, 1]:.2f} (n={len(c)})")
    print("  Correlation of levels (all 13):", round(np.corrcoef(df.reported, df.exports)[0, 1], 2))

    print("\n=== 5. How steady is the ratio of sales to exports? ===")
    r = df.ratio.dropna()
    print(r.round(2).to_string())
    same = r[(r.index <= "2025Q3")]
    rel = (same.diff().abs().dropna() / same.mean()).mean()
    print(f"  2023Q3-2025Q3 (same basis, exports>0): mean {same.mean():.2f}, sd {same.std():.2f}, "
          f"min {same.min():.2f}, max {same.max():.2f}; average quarter-to-quarter move "
          f"{100*rel:.0f}% of its level")
    gap = (df.reported - df.exports)
    print("  sales minus exports by quarter (t):", gap.round(0).astype(int).to_dict())
    cum = (df.reported.cumsum() - df.exports.cumsum()).loc[:"2025Q4"]
    print("  cumulative sales minus cumulative exports to 2025Q4 (t):", int(round(cum.iloc[-1])),
          f"= {100*cum.iloc[-1]/df.reported.loc[:'2025Q4'].sum():.1f}% of sales")
    print("  share of quarters where |sales-exports| > 10,000 t:",
          int((gap.abs() > 10000).sum()), "of", len(gap))

    print("\n=== 6. Other producers: Minas Gerais concentrate exports (25309010+28252010) by port ===")
    g = mg[mg.ncm.isin(CONC) & (mg.month >= "2023-07")].copy()
    g["year"] = g.month.str[:4]
    t = g.pivot_table(index="year", columns="port", values="t", aggfunc="sum").fillna(0)
    t["total"] = t.sum(axis=1)
    print(t.round(0).astype(int).to_string())
    print("  shares Jul 2023 - Oct 2026 (%):", (100 * t.sum() / t["total"].sum()).round(1).to_dict())
    uv = g.groupby(["year", "port"]).apply(lambda z: z.fob.sum() / z.t.sum()).unstack().round(0)
    print("  unit value, US$ per tonne FOB:\n", uv.to_string())
    il = g[g.port == "Ilheus"].groupby("month")["t"].sum()
    print("  Ilheus cargoes (month: t):", il.round(0).astype(int).to_dict())
    fy = mg[mg.ncm.isin(FINES) & (mg.port == "Vitoria") & (mg.month >= "2023-07")]
    fy = fy.groupby(fy.month.str[:4]).agg(t=("t", "sum"), fob=("fob", "sum"))
    fy["usd_per_t"] = fy.fob / fy.t
    print("  Vitoria 25309090 (Sigma by-products and fines):\n", fy.round(0).to_string())
    v26 = vit[(vit.month >= "2026-01") & vit.ncm.isin(CONC)].groupby(["month", "ncm"]).agg(
        t=("t", "sum"), fob=("fob", "sum"))
    v26["usd_per_t"] = v26.fob / v26.t
    print("  Vitoria concentrate lines in 2026:\n", v26.round(0).to_string())

    upd = json.load(open(os.path.join(DATA, "comex_updated.json")))["data"]
    print("\nComex Stat last update stamp:", upd)
    print("Lead (release date minus day 8 after quarter end): median",
          int(df.lead_days.median()), "days, range", int(df.lead_days.min()), "to", int(df.lead_days.max()))

    df.to_csv(os.path.join(HERE, "comparison.csv"), float_format="%.2f")


if __name__ == "__main__":
    main()
