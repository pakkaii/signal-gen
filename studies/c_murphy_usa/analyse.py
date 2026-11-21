"""Murphy USA: does the EIA pump-price-minus-wholesale gap forecast the
reported retail fuel margin (cents per gallon)?

Reads data/*.xls (EIA keyless history files) and reported.csv (written by
build_reported.py) and prints the results.

Signals (all in cents per gallon, quarterly averages):
  A  store-weighted regional pump price minus Gulf Coast spot (main version)
  B  store-weighted regional pump price minus New York Harbor spot (check)
  C  US average pump price minus Gulf Coast spot
  D  Gulf Coast spot price alone (the idea's reasoning: margins widen when
     wholesale falls), so its change should forecast the margin change with
     a negative sign
Targets: the margin's change from the quarter before (simple forecast "same
as last quarter") and from a year earlier (simple forecast "same as a year
ago"). Link: change in margin = a + b * change in signal, fitted on earlier
quarters only (expanding window, at least MIN_TRAIN quarters).
"""
import pathlib
import warnings

import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
MIN_TRAIN = 8
SIGNAL_LAG_DAYS = 8   # days after quarter end by which the EIA data are out

# Stores by state at 31 Dec 2025 (10-K filed 2026-02-18, Item 1), grouped
# into EIA's PADD regions. New Jersey and New York (151) are QuickChek,
# bought in January 2021, so the Central Atlantic weight starts in 2021.
WEIGHTS = {
    "R1X": 154 + 103 + 103 + 81 + 23,            # FL GA NC SC VA (Lower Atlantic)
    "R1Y": 131 + 20,                             # NJ NY (Central Atlantic)
    "R20": 48 + 27 + 43 + 50 + 55 + 21 + 5 + 93 + 43 + 39 + 7,  # Midwest
    "R30": 84 + 69 + 84 + 55 + 380 + 22,         # AL AR LA MS TX NM (Gulf Coast)
    "R40": 51 + 5,                               # CO UT (Rocky Mountain)
}   # Nevada's 4 stores (West Coast) are left out


def eia(name):
    d = pd.read_excel(DATA / f"{name}.xls", sheet_name="Data 1", skiprows=2)
    d.columns = ["date", "v"]
    return d.dropna().set_index("date")["v"] * 100     # $/gal -> cents/gal


def qmean(s):
    q = s.resample("QE").mean()
    q.index = q.index.strftime("%Y-%m-%d")
    return q


def signals():
    retail = {k: qmean(eia(f"EMM_EPMR_PTE_{k}_DPGw")) for k in WEIGHTS}
    us = qmean(eia("EMM_EPMR_PTE_NUS_DPGw"))
    gc = qmean(eia("EER_EPMRU_PF4_RGC_DPGd"))
    ny = qmean(eia("EER_EPMRU_PF4_Y35NY_DPGd"))
    r = pd.DataFrame(retail)
    w_post = pd.Series(WEIGHTS, dtype=float)
    w_pre = w_post.copy()
    w_pre["R1Y"] = 0.0
    w_post, w_pre = w_post / w_post.sum(), w_pre / w_pre.sum()
    weighted_post = (r * w_post).sum(axis=1)
    weighted_pre = (r * w_pre).sum(axis=1)
    # use the weights that apply to the quarter being forecast, in both
    # quarters of a change, so the switch in 2021 does not create a jump
    return {"us": us, "gc": gc, "ny": ny, "w_post": weighted_post,
            "w_pre": weighted_pre}


def build_frame(rep, sig):
    """One row per quarter with margin changes and signal changes."""
    idx = list(rep.index)
    allq = sorted(set(sig["gc"].index))
    pos = {q: i for i, q in enumerate(allq)}
    rows = []
    for q in idx:
        i = pos[q]
        if i < 4:
            continue
        prev, yago = allq[i - 1], allq[i - 4]
        wt = sig["w_post"] if q >= "2021-03-31" else sig["w_pre"]
        sA = wt - sig["gc"]
        sB = wt - sig["ny"]
        sC = sig["us"] - sig["gc"]
        sD = sig["gc"]
        row = {"q": q, "m": rep.loc[q],
               "m_prev": rep.get(prev, np.nan), "m_yago": rep.get(yago, np.nan)}
        for k, s in {"A": sA, "B": sB, "C": sC, "D": sD}.items():
            row[f"{k}_lvl"] = s[q]
            row[f"{k}_qq"] = s[q] - s[prev]
            row[f"{k}_yy"] = s[q] - s[yago]
        rows.append(row)
    df = pd.DataFrame(rows).set_index("q")
    df["dm_qq"] = df["m"] - df["m_prev"]
    df["dm_yy"] = df["m"] - df["m_yago"]
    return df


def backtest(df, sig_col, target, keep=None):
    d = df.dropna(subset=[sig_col, target]).copy()
    if keep is not None:
        d = d[keep(d.index)]
    base = "m_prev" if target == "dm_qq" else "m_yago"
    out = []
    for i in range(MIN_TRAIN, len(d)):
        tr = d.iloc[:i]
        b, a = np.polyfit(tr[sig_col], tr[target], 1)
        t = d.iloc[i]
        f_sig = t[base] + a + b * t[sig_col]
        out.append({"q": d.index[i], "actual": t["m"], "simple": t[base],
                    "signal": f_sig, "slope": b})
    return pd.DataFrame(out).set_index("q")


def summarise(bt, label):
    if len(bt) == 0:
        return None
    e_sig = (bt["signal"] - bt["actual"]).abs()
    e_sim = (bt["simple"] - bt["actual"]).abs()
    wins = int((e_sig < e_sim).sum())
    n = len(bt)
    p = stats.binomtest(wins, n, 0.5).pvalue if n else np.nan
    t = stats.ttest_rel(e_sig, e_sim).statistic if n > 2 else np.nan
    return {"label": label, "n": n, "wins": wins, "win%": round(100 * wins / n),
            "miss_signal": round(e_sig.mean(), 2), "miss_simple": round(e_sim.mean(), 2),
            "p_wins": round(p, 3), "t_miss": round(t, 2)}


def no_covid(ix):
    return ~((ix >= "2020-01-01") & (ix <= "2023-12-31"))


def main():
    rep = pd.read_csv(HERE / "reported.csv", dtype={"period_end": str})
    rep_s = rep.set_index("period_end")["reported_value"]
    sig = signals()
    df = build_frame(rep_s, sig)
    print(f"Reported quarters: {len(rep)} ({rep.period_end.min()} to {rep.period_end.max()})")

    print("\nCorrelation of signal change with margin change (all quarters):")
    for tgt, suf in [("dm_qq", "qq"), ("dm_yy", "yy")]:
        for k in "ABCD":
            d = df.dropna(subset=[f"{k}_{suf}", tgt])
            d2 = d[no_covid(d.index)]
            print(f"  {k} {suf}: r = {d[f'{k}_{suf}'].corr(d[tgt]):+.2f} (n {len(d)}); "
                  f"without 2020-23 r = {d2[f'{k}_{suf}'].corr(d2[tgt]):+.2f} (n {len(d2)})")
    d = df.dropna(subset=["A_lvl"])
    print(f"  levels: margin vs signal A r = {d['A_lvl'].corr(d['m']):+.2f}; "
          f"average signal A {d['A_lvl'].mean():.1f} c against margin {d['m'].mean():.1f} c "
          "(the pump price includes about 45-50 c of fuel taxes)")

    print("\nBacktests (expanding window, first forecast after", MIN_TRAIN, "quarters):")
    names = {"A": "A weighted pump - Gulf spot", "B": "B weighted pump - NYH spot",
             "C": "C US pump - Gulf spot", "D": "D Gulf spot alone"}
    results = []
    keep_bt = {}
    for tgt, suf, simple in [("dm_qq", "qq", "same as last quarter"),
                             ("dm_yy", "yy", "same as a year ago")]:
        print(f"\n Target: change from {'quarter before' if suf == 'qq' else 'year earlier'}; "
              f"simple forecast: {simple}")
        hdr = f"  {'version':30s} {'set':14s} {'n':>3s} {'wins':>5s} {'win%':>5s} " \
              f"{'miss sig':>8s} {'miss simple':>11s} {'p wins':>7s} {'t miss':>7s}"
        print(hdr)
        for k in "ABCD":
            for setname, keep in [("all", None), ("no 2020-23", no_covid)]:
                bt = backtest(df, f"{k}_{suf}", tgt, keep)
                s = summarise(bt, names[k])
                keep_bt[(k, suf, setname)] = bt
                results.append({**s, "target": suf, "set": setname})
                print(f"  {names[k]:30s} {setname:14s} {s['n']:3d} {s['wins']:5d} {s['win%']:5d} "
                      f"{s['miss_signal']:8.2f} {s['miss_simple']:11.2f} {s['p_wins']:7.3f} {s['t_miss']:7.2f}")

    print("\nBy era (all-quarters backtest, split after the fact):")
    eras = [("2016-2019", "2016-01-01", "2019-12-31"), ("2020-2023", "2020-01-01", "2023-12-31"),
            ("2024-2026", "2024-01-01", "2026-12-31")]
    for (k, suf) in [("A", "qq"), ("D", "qq"), ("A", "yy"), ("D", "yy")]:
        bt = keep_bt[(k, suf, "all")]
        parts = []
        for nm, a, b in eras:
            x = bt[(bt.index >= a) & (bt.index <= b)]
            s = summarise(x, nm)
            if s:
                parts.append(f"{nm}: {s['wins']}/{s['n']} miss {s['miss_signal']} vs {s['miss_simple']}")
        x = bt.iloc[-10:]
        s = summarise(x, "last 10")
        parts.append(f"last 10 ({x.index[0]} on): {s['wins']}/{s['n']} miss "
                     f"{s['miss_signal']} vs {s['miss_simple']}")
        print(f"  {k} {suf}: " + "; ".join(parts))

    print("\nHead to head on the same quarters: version A (change from quarter before)"
          " against each simple forecast:")
    for setname in ["all", "no 2020-23"]:
        a = keep_bt[("A", "qq", setname)]
        y = keep_bt[("A", "yy", setname)]
        common = a.index.intersection(y.index)
        a, y = a.loc[common], y.loc[common]
        e_sig = (a["signal"] - a["actual"]).abs()
        e_lq = (a["simple"] - a["actual"]).abs()
        e_ya = (y["simple"] - y["actual"]).abs()
        e_best = np.minimum(e_lq, e_ya)
        print(f"  {setname}: n {len(common)}; miss signal A {e_sig.mean():.2f}, "
              f"same as last quarter {e_lq.mean():.2f}, same as a year ago {e_ya.mean():.2f}; "
              f"A beats last quarter {(e_sig < e_lq).sum()}, beats year ago {(e_sig < e_ya).sum()}, "
              f"beats both {(e_sig < e_best).sum()}")
        if setname == "all":
            for nm, lo, hi in [("2016-2019", "2016-01-01", "2019-12-31"),
                               ("2020-2023", "2020-01-01", "2023-12-31"),
                               ("2024-2026", "2024-01-01", "2026-12-31")]:
                k = (common >= lo) & (common <= hi)
                print(f"    {nm}: n {k.sum()}; miss A {e_sig[k].mean():.2f}, last quarter "
                      f"{e_lq[k].mean():.2f}, year ago {e_ya[k].mean():.2f}; A beats year ago "
                      f"{(e_sig[k] < e_ya[k]).sum()}")

    bt = keep_bt[("A", "qq", "all")]
    print(f"\nSlope of margin change on signal A change (last fit): {bt['slope'].iloc[-1]:.2f} "
          "c of margin per c of gap")
    btD = keep_bt[("D", "qq", "all")]
    print(f"Slope of margin change on Gulf spot change (last fit): {btD['slope'].iloc[-1]:.3f} "
          "c of margin per c of wholesale")

    print("\nLast 8 quarters, version A, change from quarter before:")
    print(bt.tail(8).round(1).to_string())

    # Lead: signal complete about SIGNAL_LAG_DAYS after quarter end
    rep["qe"] = pd.to_datetime(rep.period_end)
    rep["rd"] = pd.to_datetime(rep.release_date)
    rep["days_to_release"] = (rep.rd - rep.qe).dt.days
    lead = rep["days_to_release"] - SIGNAL_LAG_DAYS
    print(f"\nDays from quarter end to first release: median {rep.days_to_release.median():.0f}, "
          f"range {rep.days_to_release.min()} to {rep.days_to_release.max()}")
    print(f"Lead after the EIA data are complete (~{SIGNAL_LAG_DAYS} days): median {lead.median():.0f}, "
          f"range {lead.min()} to {lead.max()}")
    print("Latest EIA dates in the files: retail",
          eia("EMM_EPMR_PTE_NUS_DPGw").index.max().date(), "; Gulf spot",
          eia("EER_EPMRU_PF4_RGC_DPGd").index.max().date())
    pd.DataFrame(results).to_csv(HERE / "backtest_summary.csv", index=False)
    df.round(2).to_csv(HERE / "signal_by_quarter.csv")


if __name__ == "__main__":
    main()
