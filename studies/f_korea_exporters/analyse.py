"""Pooled deep test, Korean exporters: does Korea's customs export value forecast reported revenue?

Run:  .venv/Scripts/python -I studies/f_korea_exporters/analyse.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/f_korea_exporters/analyse.py                (scores the holdout once)

Reads panel.csv and features.csv. Figure: year-on-year growth of quarterly revenue (%).
Every model forecasts dratio (change since last quarter in log(revenue / customs export value in won));
the forecast of growth is (1 + solo growth) * exp(dratio forecast) - 1. dratio = 0 is the solo signal.

Fixed before any results (see deep_results.md):
  simple forecasts   same growth as last quarter / same as a year ago; the harder one on quarters before the holdout
  no-fit             solo = customs value x last quarter's ratio; shifted = the same on months moved one month earlier
  Stage 2 (least squares, at most four inputs, 12 earlier quarters, solo where it cannot be fitted)
                     own history, exchange rate, destination split, price, timing, memory split, Wikipedia, peers
  Stage 3            ridge, lasso, tree, forest, boosting on all full-lead inputs (16 earlier quarters); ridge with peers
  views              all tested quarters; outside 2020-2023 with models refitted without those years
  holdout            last eight calendar quarters; one full-lead forecaster (solo unless a fitted one beats it on
                     both views by 5% of the miss) and one peer forecaster named before it
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh  # noqa: E402

pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
NAMES = {"skhynix": "SK hynix", "samsung_mem": "Samsung Electronics (memory division)", "samyang": "Samyang Foods"}
COMP = list(NAMES)
FIRST_TEST = "2017-03-31"
STAGE2 = {"own history": ["lag1", "lag4"], "exchange rate": ["dfx"], "destination split": ["dchina", "dus"],
          "price (export price index, unit value)": ["dprice", "duv"], "timing (one-month lag)": ["lagmix"],
          "memory split": ["dmem"], "Wikipedia views": ["dwiki"]}
PEER = ["micron_gap", "peer_dr", "has_peer"]
FULL = ["lag1", "lag4", "dfx", "dchina", "dus", "dprice", "duv", "lagmix", "dmem", "dwiki"]
MARGIN = 0.05


def to_growth(solo, yhat):
    return ((1 + solo / 100) * np.exp(np.clip(yhat, -1, 1)) - 1) * 100


def verdict(n, w, miss, base, exn, exw, exmiss, exbase, hn, hw, hmiss, hbase):
    """The brief's rule, against whichever forecast is given as the base."""
    if n == 0:
        return "not testable"
    better = miss < base and (exn == 0 or exmiss < exbase)
    if n < 12:
        return "promising but too few quarters to trust" if better else "skip"
    hold_ok = hn > 0 and hw >= np.ceil(hn * 5 / 8) and hmiss < hbase
    if better and w / n >= 0.7 and (exn == 0 or exw / exn >= 0.7) and hold_ok:
        return "worth building"
    if better and (hn == 0 or hmiss < hbase):
        return "build with caution"
    return "skip"


def main():
    f = pd.read_csv(HERE / "features.csv", parse_dates=["period_end", "release_date", "asof", "last_month_public"])
    f["scope"] = f.scope.fillna("")
    f = f[f.period_end >= "2014-03-31"]
    H = {h: g.sort_values(["period_end", "company"]).reset_index(drop=True) for h, g in f.groupby("h")}
    m = H[3]
    per = m.period_end.dt.strftime("%Y-%m-%d")
    comp = m.company
    actual = m.growth.where(~m.scope.str.contains("exclude"))
    y = m.y.where(~m.scope.str.contains("exclude"))
    solo = m.solo
    zero = pd.Series(0.0, index=m.index)
    for h in H:
        for c in COMP:
            H[h]["co_" + c] = (H[h].company == c).astype(float)
    CO = ["co_" + c for c in COMP]

    def X(h, cols):
        return H[h][cols].fillna(0.0)

    test_all = sorted(p for p in per.unique() if p >= FIRST_TEST)
    pre, hold = dh.split_holdout(test_all)
    in_pre, in_hold = per.isin(pre), per.isin(hold)
    nc = dh.not_covid(per)
    ok = actual.notna() & solo.notna()
    nname, naive, nmiss = dh.harder_naive(actual, {"same growth as last quarter": m.last_growth, "same as a year ago": zero},
                                          in_pre & ok & m.last_growth.notna())
    other_naive = zero if nname.startswith("same growth") else m.last_growth
    print(f"Panel rows with inputs: {len(m)}; tested quarters {test_all[0]} to {test_all[-1]} ({len(test_all)}); holdout {hold[0]} to {hold[-1]}")
    print("Rows per company (tested, before holdout / holdout):",
          {c: (int((in_pre & ok & (comp == c)).sum()), int((in_hold & ok & (comp == c)).sum())) for c in COMP})
    print("Stage 1 simple forecasts before the holdout (average miss, points):", {k: round(v, 1) for k, v in nmiss.items()}, "->", nname)
    print("  outside 2020-23:", {k: round(float((v - actual)[in_pre & nc & ok & m.last_growth.notna()].abs().mean()), 1)
                                 for k, v in {"last quarter": m.last_growth, "year ago": zero}.items()})

    # ------------------------------------------------ first check: does customs see the company?
    p = pd.read_csv(HERE / "panel.csv", parse_dates=["period_end"])
    lim = hold[0] if not dh.SHOW_HOLDOUT else "2999"
    rows = []
    for c, g in p.groupby("company"):
        g = g[g.period_end.dt.strftime("%Y-%m-%d") < lim].sort_values("period_end")
        g = g[g.ratio.notna()]
        for label, gg in (("all", g), ("outside 2020-23", g[~g.period_end.dt.year.isin([2020, 2021, 2022, 2023])])):
            lr = np.log(gg.ratio)
            cy = gg.customs_krw_bn / gg.customs_krw_bn.shift(4) - 1
            ry = gg.value_krw_bn / gg.value_krw_bn.shift(4) - 1
            dq_r, dq_c = np.log(gg.value_krw_bn).diff(), np.log(gg.customs_krw_bn).diff()
            rows.append({"company": c, "quarters": label, "n": len(gg), "ratio_median": round(gg.ratio.median(), 3),
                         "ratio_first": round(gg.ratio.iloc[0], 3), "ratio_last": round(gg.ratio.iloc[-1], 3),
                         "ratio_move_per_quarter_pct": round(float(lr.diff().abs().median() * 100), 1),
                         "corr_yoy_growth": round(float(ry.corr(cy)), 2), "corr_qoq_change": round(float(dq_r.corr(dq_c)), 2),
                         "corr_change_in_yoy": round(float(ry.diff().corr(cy.diff())), 2)})
    sees = pd.DataFrame(rows)
    sees.to_csv(HERE / "sees_company.csv", index=False)
    print("\n=== Does customs see the company? (ratio = revenue / customs export value of the product, in won) ===")
    print(sees.to_string(index=False))
    pre_all = in_pre & ok
    print("\nInputs against dratio before the holdout (correlation, all / outside 2020-23):")
    for col in FULL + PEER[:2]:
        a = m[col][pre_all & m[col].notna()]
        print(f"  {col:11s} n={len(a):3d}  {a.corr(y[a.index]):5.2f} / {m[col][pre_all & nc & m[col].notna()].corr(y[pre_all & nc]):5.2f}")

    # ------------------------------------------------ forecasters
    def run(cols, make, mask=None, h=3, min_p=12, need=None):
        Xf = X(3, cols + CO) if make is not None else None
        Xp = X(h, cols + CO)
        yy = y if need is None else y.where(m[need].notna().all(axis=1))
        out = dh.walk_forward(yy, Xf, zero, per, test_all, make, train_mask=mask, min_train_periods=min_p, X_pred=Xp)
        out = out.where(m[need].notna().any(axis=1), 0.0) if need is not None else out
        return to_growth(H[h].solo, out.fillna(0.0)).where(per.isin(test_all))

    def build(mask):
        F = {"solo: customs x last ratio (no-fit)": solo.where(per.isin(test_all)),
             "timing: months shifted one earlier (no-fit)": m.solo_shift.where(per.isin(test_all))}
        for name, cols in STAGE2.items():
            F["S2 " + name] = run(cols, dh.ols, mask, need=cols)
        F["S2 peers (Micron, other chip maker)"] = run(PEER, dh.ols, mask, need=["micron_gap"])
        for k, mk in {**dh.linear_models(), **dh.tree_models()}.items():
            F["S3 " + k] = run(FULL, mk, mask, min_p=16)
        F["S3 ridge with peers"] = run(FULL + PEER, dh.linear_models()["ridge"], mask, min_p=16)
        return F

    F_all, F_ex = build(None), build(nc)
    eras = {"all tested": in_pre | in_hold if dh.SHOW_HOLDOUT else in_pre, "before holdout": in_pre,
            "2017-19": per.between("2017-01-01", "2019-12-31"), "2020-23": per.between("2020-01-01", "2023-12-31"),
            "2024 before holdout": in_pre & (per >= "2024-01-01")}
    eras_ex = {"outside 2020-23 (refit)": (in_pre | in_hold if dh.SHOW_HOLDOUT else in_pre) & nc,
               "outside 2020-23 before holdout (refit)": in_pre & nc}
    if dh.SHOW_HOLDOUT:
        eras["holdout"] = in_hold
        eras_ex["holdout (refit)"] = in_hold
    simple = {"simple: " + nname: naive, "simple (other)": other_naive}
    S = pd.concat([dh.summarise({**simple, **F_all}, actual, naive, eras, comp),
                   dh.summarise({**simple, **F_ex}, actual, naive, eras_ex, comp)], ignore_index=True)
    # the same forecasters judged against the solo signal
    V = pd.concat([dh.summarise(F_all, actual, solo, eras, comp), dh.summarise(F_ex, actual, solo, eras_ex, comp)], ignore_index=True)
    S = S.merge(V[["forecaster", "era", "group", "wins", "avg_miss_simple"]].rename(columns={"wins": "wins_v_solo", "avg_miss_simple": "avg_miss_solo"}),
                on=["forecaster", "era", "group"], how="left")
    S.to_csv(HERE / "summary.csv", index=False)
    show = ["before holdout", "outside 2020-23 before holdout (refit)"] + (["holdout"] if dh.SHOW_HOLDOUT else [])
    print("\n=== All companies: wins against the simple forecast / rows, average miss, direction ===")
    print(dh.wide(S, "ALL", show).to_string())
    print("\n=== Against the solo signal: wins / rows, average miss (solo's miss in summary.csv) ===")
    print(dh.wide(V, "ALL", show, cols=("wins", "n", "avg_miss")).to_string())
    for c in COMP:
        print(f"\n--- {NAMES[c]} ---")
        print(dh.wide(S, c, show).to_string())

    # ------------------------------------------------ choice of named forecasters (before the holdout)
    def miss(Fd, name, mask):
        r = mask & ok & Fd[name].notna()
        return float((Fd[name] - actual)[r].abs().mean())

    solo_name = "solo: customs x last ratio (no-fit)"
    base_all, base_ex = miss(F_all, solo_name, in_pre), miss(F_ex, solo_name, in_pre & nc)
    cand = []
    for k in F_all:
        if k == solo_name or "peer" in k:
            continue
        a, e = miss(F_all, k, in_pre), miss(F_ex, k, in_pre & nc)
        cand.append((k, a, e, a < base_all * (1 - MARGIN) and e < base_ex * (1 - MARGIN)))
    print(f"\nBefore the holdout, solo misses by {base_all:.2f} (all) and {base_ex:.2f} (outside 2020-23). Challengers:")
    for k, a, e, good in cand:
        print(f"  {k:48s} {a:7.2f} {e:7.2f} {'beats solo by 5% on both' if good else ''}")
    winners = [(k, a / base_all + e / base_ex) for k, a, e, good in cand if good]
    named_full = min(winners, key=lambda t: t[1])[0] if winners else solo_name
    named_peer = "S2 peers (Micron, other chip maker)"
    dh.frozen_choices(target="year-on-year growth of quarterly revenue; models fit dratio", simple_forecast=nname,
                      named_full_lead=named_full, named_peer=named_peer, margin_rule="fitted challenger must beat solo by 5% on both views",
                      first_test=FIRST_TEST, holdout=f"{hold[0]} to {hold[-1]}", inputs_full=FULL, inputs_peer=PEER,
                      settings="least squares needs 12 earlier quarters, ridge/lasso/trees 16; protocol tree settings")

    # ------------------------------------------------ verdict table for the named forecasters
    rows = []
    for tag, name in (("full", named_full), ("peer", named_peer), ("solo", solo_name)):
        for g in ["ALL"] + COMP:
            gm = pd.Series(True, index=m.index) if g == "ALL" else comp == g
            allm = (in_pre | in_hold) if dh.SHOW_HOLDOUT else in_pre
            a = dh.score(F_all[name], actual, naive, allm & gm) or {"n": 0, "wins": 0, "avg_miss": np.nan, "avg_miss_simple": np.nan, "direction": np.nan, "big_n": 0, "big_wins": 0}
            e = dh.score(F_ex[name], actual, naive, allm & nc & gm) or {"n": 0, "wins": 0, "avg_miss": np.nan, "avg_miss_simple": np.nan}
            hh = (dh.score(F_all[name], actual, naive, in_hold & gm) if dh.SHOW_HOLDOUT else None) or {"n": 0, "wins": 0, "avg_miss": np.nan, "avg_miss_simple": np.nan, "direction": np.nan, "big_n": 0, "big_wins": 0}
            sa = dh.score(F_all[name], actual, solo, allm & gm) or {"wins": 0, "avg_miss_simple": np.nan}
            se = dh.score(F_ex[name], actual, solo, allm & nc & gm) or {"wins": 0, "avg_miss_simple": np.nan}
            sh = (dh.score(F_all[name], actual, solo, in_hold & gm) if dh.SHOW_HOLDOUT else None) or {"wins": 0, "avg_miss_simple": np.nan}
            r = allm & gm & ok & F_all[name].notna()
            oth = dh.score(F_all[name], actual, other_naive, in_hold & gm) if dh.SHOW_HOLDOUT else None
            rows.append({"named": tag, "forecaster": name, "company": g, "name": NAMES.get(g, "All companies"),
                         "tested": a["n"], "wins": a["wins"], "miss": a["avg_miss"], "miss_simple": a["avg_miss_simple"],
                         "median_miss": round(float((F_all[name] - actual)[r].abs().median()), 2) if r.sum() else np.nan,
                         "median_miss_simple": round(float((naive - actual)[r].abs().median()), 2) if r.sum() else np.nan,
                         "wins_v_solo": sa["wins"], "miss_solo": sa["avg_miss_simple"], "direction": a["direction"],
                         "big_n": a["big_n"], "big_wins": a["big_wins"],
                         "ex_n": e["n"], "ex_wins": e["wins"], "ex_miss": e["avg_miss"], "ex_miss_simple": e["avg_miss_simple"],
                         "ex_wins_v_solo": se["wins"], "ex_miss_solo": se["avg_miss_simple"],
                         "hold_n": hh["n"], "hold_wins": hh["wins"], "hold_miss": hh["avg_miss"], "hold_miss_simple": hh["avg_miss_simple"],
                         "hold_direction": hh["direction"], "hold_big_n": hh["big_n"], "hold_big_wins": hh["big_wins"],
                         "hold_wins_v_solo": sh["wins"], "hold_miss_solo": sh["avg_miss_simple"],
                         "hold_wins_v_other_simple": oth["wins"] if oth else np.nan, "hold_miss_other_simple": oth["avg_miss_simple"] if oth else np.nan,
                         "verdict": verdict(a["n"], a["wins"], a["avg_miss"], a["avg_miss_simple"], e["n"], e["wins"], e["avg_miss"], e["avg_miss_simple"],
                                            hh["n"], hh["wins"], hh["avg_miss"], hh["avg_miss_simple"]),
                         "verdict_v_solo": "is the solo signal" if name == solo_name else
                         verdict(a["n"], sa["wins"], a["avg_miss"], sa["avg_miss_simple"], e["n"], se["wins"], e["avg_miss"], se["avg_miss_simple"],
                                 hh["n"], sh["wins"], hh["avg_miss"], sh["avg_miss_simple"])})
    Vd = pd.DataFrame(rows)
    Vd.to_csv(HERE / "verdicts.csv", index=False)
    print("\n=== Named forecasters ===")
    print(Vd.drop(columns=["forecaster", "name"]).to_string(index=False))
    n_co = [r for r in rows if r["named"] == "full" and r["company"] != "ALL" and r["tested"] >= 12]
    from scipy.stats import binom
    ch = sum((1 - binom.cdf(int(np.ceil(0.7 * r["tested"])) - 1, r["tested"], 0.5)) * (1 - binom.cdf(4, max(r["hold_n"], 1), 0.5)) for r in n_co)
    print(f"Companies expected to clear the win-count bars by chance (coin toss each quarter): {ch:.2f} of {len(n_co)}")

    # ------------------------------------------------ timeline and lead
    tl = []
    cols_named = None if named_full == solo_name else [v for k, v in STAGE2.items() if "S2 " + k == named_full]
    for h in sorted(H, reverse=True):
        if named_full == solo_name:
            fc = H[h].solo.where(per.isin(test_all))
        elif cols_named:
            fc = run(cols_named[0], dh.ols, None, h=h, need=cols_named[0])
        else:
            fc = run(FULL, {**dh.linear_models(), **dh.tree_models()}[named_full.replace("S3 ", "")], None, h=h, min_p=16)
        for era, em in {"before holdout": in_pre, "outside 2020-23 before holdout": in_pre & nc, **({"holdout": in_hold} if dh.SHOW_HOLDOUT else {})}.items():
            for g in ["ALL"] + COMP:
                gm = em if g == "ALL" else em & (comp == g)
                s = dh.score(fc, actual, naive, gm)
                if s:
                    tl.append({"days_before": h, "era": era, "company": g, "n": s["n"], "wins": s["wins"], "avg_miss": s["avg_miss"],
                               "avg_miss_simple": s["avg_miss_simple"], "months_public": round(float(H[h].n_months[gm].mean()), 2)})
    T = pd.DataFrame(tl)
    T.to_csv(HERE / "timeline.csv", index=False)
    print("\n=== Timeline: named full-lead forecast, average miss by days before release ===")
    print(T[T.company == "ALL"].pivot(index="days_before", columns="era", values="avg_miss").sort_index(ascending=False).to_string())
    print(T[T.era == "before holdout"].pivot(index="days_before", columns="company", values="avg_miss").sort_index(ascending=False).to_string())
    lead = (m.release_date - m.last_month_public).dt.days
    print("\nLead (days from the last month's customs detail, assumed public on the 15th, to the release): median by company",
          lead.groupby(comp).median().to_dict(), "min", lead.groupby(comp).min().to_dict())
    fo = pd.DataFrame({"company": comp, "period_end": per, "actual": actual, "simple": naive, **{k: v for k, v in F_all.items()}})
    fo = fo[per.isin(test_all if dh.SHOW_HOLDOUT else pre)]
    fo.round(2).to_csv(HERE / "forecasts.csv", index=False)


if __name__ == "__main__":
    main()
