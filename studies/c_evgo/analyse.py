"""EVgo: does the count of EVgo DC fast ports in the DOE Station Locator forecast
the stalls EVgo reports?

Reads data/afdc_evgo_latest.json (today's snapshot), reported.csv,
reported_new_stalls.csv and data/nrel_trends_evgo.csv; prints results.
"""
import csv
import json
import os
import re

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MIN_TRAIN = 6


def load_snapshot():
    d = json.load(open(os.path.join(DATA, "afdc_evgo_latest.json"), encoding="utf-8"))
    df = pd.DataFrame(d["fuel_stations"])
    df["od"] = pd.to_datetime(df["open_date"])
    df["dc"] = df["ev_dc_fast_num"].fillna(0)
    return df


def load_reported(name):
    r = pd.read_csv(os.path.join(HERE, name), parse_dates=["period_end", "release_date"])
    return r.set_index("period_end")["reported_value"].astype(float), r.set_index("period_end")["release_date"]


def backtest(x, y, prev, label, excl=False):
    """Expanding-window OLS y = a + b x; simple forecast = prev (last quarter)."""
    df = pd.DataFrame({"x": x, "y": y, "prev": prev}).dropna()
    if excl:
        df = df[(df.index.year < 2020) | (df.index.year > 2023)]
    out = []
    for i in range(MIN_TRAIN, len(df)):
        tr = df.iloc[:i]
        b, a = np.polyfit(tr.x, tr.y, 1)
        row = df.iloc[i]
        out.append((df.index[i], row.y, a + b * row.x, row.x, row.prev))
    res = pd.DataFrame(out, columns=["period", "actual", "fit", "raw", "simple"]).set_index("period")
    if res.empty:
        print(f"  {label}: no periods to test")
        return res
    e_fit = (res.fit - res.actual).abs()
    e_raw = (res.raw - res.actual).abs()
    e_sim = (res.simple - res.actual).abs()
    corr = df.x.corr(df.y)
    print(f"  {label}: tested {len(res)} ({res.index[0].date()} to {res.index[-1].date()}); "
          f"fitted signal won {int((e_fit < e_sim).sum())}, raw ports won {int((e_raw < e_sim).sum())}; "
          f"avg miss fitted {e_fit.mean():.0f}, raw {e_raw.mean():.0f}, simple {e_sim.mean():.0f}; "
          f"corr(signal, figure) over {len(df)} periods = {corr:.2f}")
    return res


def main():
    snap = load_snapshot()
    stalls, rel = load_reported("reported.csv")
    new, rel_new = load_reported("reported_new_stalls.csv")
    qe = pd.date_range("2021-03-31", "2026-09-30", freq="QE")
    S = pd.Series([snap.loc[snap.od <= t, "dc"].sum() for t in qe], index=qe)
    dS = S.diff()

    print("Snapshot: %d stations, %d DC fast ports, file updated %s" % (
        len(snap), snap.dc.sum(), snap.updated_at.max()[:10]))
    print("Largest single open dates (bulk re-dating):")
    big = snap.groupby("open_date").agg(stations=("id", "count"), ports=("dc", "sum")).sort_values("ports").tail(3)
    print(big.to_string())

    # point-in-time counts from NREL quarterly reports: share x national total
    pit = {}
    for r in csv.DictReader(open(os.path.join(DATA, "nrel_trends_evgo.csv"), encoding="utf-8")):
        m1 = re.search(r"EVgo = ([\d.]+)% of public DC fast", r["note"])
        m2 = re.search(r"national public DC fast total = ([\d,]+)", r["note"])
        if m1 and m2:
            pit[pd.Timestamp(r["quarter_end"])] = float(m1.group(1)) / 100 * float(m2.group(1).replace(",", ""))
    P = pd.Series(pit).sort_index()

    tab = pd.DataFrame({"reported_stalls": stalls, "reported_new": new,
                        "snapshot_ports": S, "snapshot_change": dS,
                        "pit_ports_approx": P.round(0)}).loc["2021-06-30":]
    tab["reported_change"] = tab.reported_stalls.diff()
    tab["days_to_release"] = (rel.reindex(tab.index) - tab.index).dt.days
    print("\nQuarter table (pit = NREL report share x national total, +/- about 15 ports):")
    print(tab.to_string(float_format=lambda v: f"{v:.0f}"))

    print("\nA. Net change in stalls in operation vs change in snapshot ports (simple = last quarter's change)")
    dR = stalls.diff().reindex(qe)
    # change only where both quarter ends are reported and consecutive
    ok = stalls.reindex(qe).notna() & stalls.reindex(qe).shift(1).notna()
    dR = (stalls.reindex(qe) - stalls.reindex(qe).shift(1)).where(ok)
    for excl in (False, True):
        backtest(dS, dR, dR.shift(1), "excluding 2020-2023" if excl else "all periods", excl)

    print("\nB. Gross new stalls added vs snapshot ports opened in quarter (simple = last quarter's new stalls)")
    N = new.reindex(qe)
    for excl in (False, True):
        backtest(dS, N, N.shift(1), "excluding 2020-2023" if excl else "all periods", excl)

    print("\nC. Point-in-time check, 2021Q3-2024Q2: change in NREL-report ports vs reported net change")
    dP = P.diff()
    both = pd.DataFrame({"dP": dP, "dR": dR, "dS": dS}).dropna()
    print(both.round(0).to_string())
    print(f"  corr(point-in-time change, reported change) = {both.dP.corr(both.dR):.2f}; "
          f"corr(snapshot change, reported change) = {both.dS.corr(both.dR):.2f} over {len(both)} quarters")
    # raw point-in-time change used directly as the forecast (levels match ~1:1, so no fit)
    sim = dR.shift(1).reindex(both.index)
    t = both.assign(sim=sim).dropna()
    eP, eSim = (t.dP - t.dR).abs(), (t.sim - t.dR).abs()
    print(f"  point-in-time change as forecast: won {int((eP < eSim).sum())} of {len(t)}; "
          f"avg miss {eP.mean():.0f} vs simple {eSim.mean():.0f}")
    lvl = pd.DataFrame({"P": P, "R": stalls, "S": S}).dropna()
    print(f"  level ratio point-in-time/reported: {(lvl.P / lvl.R).min():.2f} to {(lvl.P / lvl.R).max():.2f}; "
          f"snapshot/reported: {(lvl.S / lvl.R).min():.2f} to {(lvl.S / lvl.R).max():.2f}")

    d = tab.days_to_release.dropna()
    print(f"\nLead: release {d.min():.0f} to {d.max():.0f} days after quarter end (median {d.median():.0f}).")


if __name__ == "__main__":
    main()
