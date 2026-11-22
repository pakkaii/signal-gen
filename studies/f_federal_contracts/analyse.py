"""Federal contracts deep test: do the dollars the US government commits to a contractor
(USAspending obligations) forecast the revenue growth it reports?

Run:  .venv/Scripts/python -I studies/f_federal_contracts/analyse.py [--no-holdout]

Reads panel.csv (build_panel.py), features.csv and monthly_obligations.csv (features.py),
scope_changes.csv. Writes sees_company.csv, summary.csv, verdicts.csv, forecasts.csv, timeline.csv.

Target: year-on-year growth of the quarterly figure, in percent. Every fitted choice uses only
earlier calendar quarters; the last eight calendar quarters are the holdout.
"""
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh   # noqa: E402
from companies import COMPANIES   # noqa: E402

LAGS = (0, 1, 2, 3, 4)
SEE_BAR = 0.30          # first check: best correlation of obligations growth with revenue growth, lags 0 to 4
CLIP = 50.0             # inputs to the fitted model are capped at +/-50 points
MARGIN = 0.05           # a challenger must beat the no-fit forecaster by 5% of the miss on both views
pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 40)


def load():
    p = pd.read_csv(HERE / "panel.csv", keep_default_na=False, na_values=[""])
    f = pd.read_csv(HERE / "features.csv")
    for t in [t for t in COMPANIES if t not in set(f["company"])]:
        print("no features for", t, "- left out (run get_data.py usa and features.py)")
        del COMPANIES[t]
    p = p[p["company"].isin(list(COMPANIES))]
    p = p.merge(f.drop(columns=["release_date"]), on=["company", "period_end"], how="left")
    p = p.sort_values(["company", "period_end"]).reset_index(drop=True)
    pe = pd.to_datetime(p["period_end"])
    g = p.groupby("company")
    gap1 = (pe - pd.to_datetime(g["period_end"].shift(1))).dt.days.between(75, 125)
    gap4 = (pe - pd.to_datetime(g["period_end"].shift(4))).dt.days.between(350, 380)
    p["scope_change"] = False
    for _, r in pd.read_csv(HERE / "scope_changes.csv").iterrows():
        p.loc[(p["company"] == r["company"]) & (p["period_end"] >= r["first_period_end"]) & (p["period_end"] <= r["last_period_end"]), "scope_change"] = True
    p["growth"] = p["yoy_growth_pct"].where(~p["scope_change"])
    g = p.groupby("company")
    # the simple forecasts are built from undistorted quarters only (a quarter right after an acquisition window is not tested)
    p["prev_growth"] = g["growth"].shift(1).where(gap1)
    p["year_ago_growth"] = g["growth"].shift(4).where(gap4)
    p["rev_year_ago_reported"] = g["revenue_usd_m"].shift(4).where(gap4)
    p["prev_dy"] = (g["growth"].shift(1) - g["growth"].shift(2)).where(gap1)
    # a scope change in any of the last four quarters spoils a ratio averaged over them
    p["_sc"] = p["scope_change"].astype(float)
    g = p.groupby("company")
    p["scope_recent"] = (sum(g["_sc"].shift(i).fillna(0) for i in range(1, 6)) > 0)
    qe = pe.dt.to_period("Q").dt.end_time.dt.normalize()
    prev_qe = (pe.dt.to_period("Q") - 1).dt.end_time.dt.normalize()
    p["bucket"] = np.where((pe - prev_qe).dt.days < (qe - pe).dt.days, prev_qe.dt.strftime("%Y-%m-%d"), qe.dt.strftime("%Y-%m-%d"))
    p["first_test"] = p["company"].map(lambda t: COMPANIES[t]["first_test"])
    return p


def quarterly_obligations(p):
    """Today's data, pro forma and as owned, summed to each company's fiscal quarters; with lags."""
    m = pd.read_csv(HERE / "monthly_obligations.csv")
    out = {}
    for t, g in m.groupby("company"):
        s = g.set_index(pd.PeriodIndex(g["month"], freq="M"))
        full = pd.period_range(s.index.min(), s.index.max(), freq="M")
        out[t] = s.reindex(full).fillna(0.0)
    return out


def qsum(series, period_end, n_quarters, lag_quarters, first):
    """Sum of a monthly series over n_quarters fiscal quarters ending lag_quarters before period_end."""
    last = pd.Timestamp(period_end).to_period("M")
    if pd.Timestamp(period_end).day < 15:
        last -= 1
    last -= 3 * lag_quarters
    idx = pd.period_range(last - 3 * n_quarters + 1, last, freq="M")
    if idx[0] < first or idx[-1] > series.index.max():
        return np.nan
    return float(series.reindex(idx).sum())


def first_check(p, pre_rows):
    """Does the signal see the company? Uses today's obligations data, quarters before the holdout only."""
    mo = quarterly_obligations(p)
    rows, cols = [], {}
    for t in COMPANIES:
        d = p[p["company"] == t]
        first = mo[t].index.min()
        pro, own = mo[t]["obligations_pro_forma_usd_m"], mo[t]["obligations_as_owned_usd_m"]
        r = {"company": t, "name": COMPANIES[t]["name"], "figure": COMPANIES[t]["target"]}
        use = d.index[pre_rows[d.index] & d["growth"].notna()]
        r["quarters_used"] = len(use)
        # share of the figure visible as prime obligations: four quarters of obligations over four quarters of revenue
        rev4 = d["revenue_usd_m"].rolling(4).sum()
        obl4 = pd.Series([qsum(own, e, 4, 0, first) for e in d["period_end"]], index=d.index)
        share = (obl4 / rev4)[use]
        r["share_visible_median"], r["share_visible_min"], r["share_visible_max"] = share.median().round(2), share.min().round(2), share.max().round(2)
        tot4 = d["company_total_revenue_usd_m"].rolling(4).sum()
        r["figure_share_of_company_revenue"] = (rev4 / tot4)[use].median().round(2)
        r["defense_share_of_obligations"] = d.loc[use, "defense_share_of_obligations_t12"].median().round(2)
        # steadiness of the ratio against the size of what is being forecast
        ratio4 = (obl4 / rev4)
        obl1 = pd.Series([qsum(own, e, 1, 0, first) for e in d["period_end"]], index=d.index)
        ratio1 = obl1 / d["revenue_usd_m"]
        r["ratio_4q_typical_quarterly_move_pct"] = (100 * ratio4.pct_change().abs())[use].median().round(1)
        r["ratio_1q_typical_quarterly_move_pct"] = (100 * ratio1.pct_change().abs())[use].median().round(1)
        r["growth_typical_size_pts"] = d.loc[use, "growth"].abs().median().round(1)
        r["growth_typical_quarterly_change_pts"] = (d["growth"] - d["prev_growth"]).abs()[use].median().round(1)
        best = (-9, None)
        for nq in (1, 2, 4):
            for lag in LAGS:
                cur = pd.Series([qsum(pro, e, nq, lag, first) for e in d["period_end"]], index=d.index)
                old = pd.Series([qsum(pro, e, nq, lag + 4, first) for e in d["period_end"]], index=d.index)
                og = 100 * (cur / old - 1).where(old > 1)
                x, y = og[use], d.loc[use, "growth"]
                ok = x.notna() & y.notna()
                c_lv = x[ok].corr(y[ok]) if ok.sum() >= 8 else np.nan
                dx, dy = og - og.shift(1), d["growth"] - d["prev_growth"]
                ok2 = dx[use].notna() & dy[use].notna()
                c_ch = dx[use][ok2].corr(dy[use][ok2]) if ok2.sum() >= 8 else np.nan
                r[f"corr_growth_{nq}q_lag{lag}"] = round(c_lv, 2) if pd.notna(c_lv) else np.nan
                r[f"corr_changes_{nq}q_lag{lag}"] = round(c_ch, 2) if pd.notna(c_ch) else np.nan
                if nq == 4 and pd.notna(c_lv) and c_lv > best[0]:
                    best = (c_lv, lag)
                if nq == 4:
                    cols[(t, lag)] = og
        r["best_lag_4q_today_data"], r["best_corr_4q"] = best[1], round(best[0], 2)
        r["sees_the_company"] = bool(best[0] >= SEE_BAR)
        rows.append(r)
    return pd.DataFrame(rows)


def main():
    p = load()
    per, co = p["bucket"], p["company"]
    actual = p["growth"]
    testable = (per >= p["first_test"]) & actual.notna() & p["prev_growth"].notna()
    test_all = sorted(per[testable & (per >= "2016-03-31")].unique())
    pre, hold = dh.split_holdout(test_all)
    notcov = dh.not_covid(per)
    in_pre = per.isin(pre) & testable
    in_hold = per.isin(hold) & testable
    print(f"{co.nunique()} companies; tested calendar quarters {test_all[0]}..{test_all[-1]} ({len(test_all)}); holdout {hold[0]}..{hold[-1]}")
    print("tested rows by company (before holdout / holdout):", {t: (int((in_pre & (co == t)).sum()), int((in_hold & (co == t)).sum())) for t in COMPANIES})
    lead = (pd.to_datetime(p["release_date"]) - pd.to_datetime(p["period_end"])).dt.days
    print("release, days after quarter end (median by company):", lead[testable].groupby(co).median().astype(int).to_dict())

    # ---------------- first check
    chk = first_check(p, in_pre)
    chk.to_csv(HERE / "sees_company.csv", index=False)
    show = ["company", "quarters_used", "share_visible_median", "share_visible_min", "share_visible_max", "figure_share_of_company_revenue",
            "defense_share_of_obligations", "ratio_4q_typical_quarterly_move_pct", "ratio_1q_typical_quarterly_move_pct", "growth_typical_size_pts",
            "growth_typical_quarterly_change_pts", "best_lag_4q_today_data", "best_corr_4q", "sees_the_company"]
    print("\nFirst check: does the signal see the company? (today's data, quarters before the holdout)")
    print(chk[show].T.to_string())
    for nq in (1, 2, 4):
        print(f"\ncorrelation of obligations growth ({nq}-quarter sums) with revenue growth, by lag in quarters; then changes against changes")
        print(chk.set_index("company")[[f"corr_growth_{nq}q_lag{k}" for k in LAGS] + [f"corr_changes_{nq}q_lag{k}" for k in LAGS]].to_string())
    sees = dict(zip(chk["company"], chk["sees_the_company"]))
    seen = co.map(sees)

    # ---------------- simple forecasts, harder one per company on quarters before the holdout
    cands = {"same growth as last quarter": p["prev_growth"], "same growth as a year ago": p["year_ago_growth"]}
    naive = pd.Series(np.nan, index=p.index)
    other = pd.Series(np.nan, index=p.index)
    harder = {}
    for t in COMPANIES:
        rows = in_pre & (co == t) & p["year_ago_growth"].notna()
        nm, _, miss = dh.harder_naive(actual, cands, rows)
        harder[t] = (nm, {k: round(v, 2) for k, v in miss.items()})
        naive[co == t] = cands[nm][co == t]
        other[co == t] = [v for k, v in cands.items() if k != nm][0][co == t]
    print("\nharder simple forecast per company (average miss before the holdout, points of growth):")
    for t, v in harder.items():
        print(f"  {t}: {v[0]}  {v[1]}")

    # ---------------- forecasters
    F = {}
    F["A no-fit: growth of trailing-year obligations, newest data"] = p["g0_d3"]
    # best lag per company, chosen on quarters before the holdout (average of the two views)
    best_lag, lag_table = {}, []
    for t in COMPANIES:
        res = {}
        for k in LAGS:
            f = p[f"g{k}_d3"]
            r1 = in_pre & (co == t) & f.notna()
            r2 = r1 & notcov
            m1 = (f[r1] - actual[r1]).abs().mean() if r1.sum() >= 6 else np.nan
            m2 = (f[r2] - actual[r2]).abs().mean() if r2.sum() >= 4 else m1
            res[k] = np.nanmean([m1, m2]) if pd.notna(m1) else np.nan
            lag_table.append({"company": t, "lag_quarters": k, "n": int(r1.sum()), "miss_all": m1, "miss_outside_2020_23": m2})
        best_lag[t] = min((k for k in LAGS if pd.notna(res[k])), key=lambda k: res[k], default=0)
    print("\nno-fit forecaster by lag, average miss before the holdout (points):")
    print(pd.DataFrame(lag_table).pivot(index="company", columns="lag_quarters", values="miss_all").round(1).to_string())
    print("best lag per company:", best_lag)
    fb = pd.Series(np.nan, index=p.index)
    for t in COMPANIES:
        fb[co == t] = p.loc[co == t, f"g{best_lag[t]}_d3"]
    F["B no-fit at the company's best lag"] = fb
    # ratio: trailing-year obligations times the average of the last four quarters' revenue-to-obligations ratio
    ratio = p["revenue_usd_m"] / p["t12_0_d3"].where(p["t12_0_d3"] > 1)
    avg_ratio = sum(p.groupby("company")["revenue_usd_m"].shift(i) / p.groupby("company")["t12_0_d3"].shift(i).where(lambda s: s > 1) for i in range(1, 5)) / 4
    fc = 100 * (p["t12_0_d3"] * avg_ratio / p["rev_year_ago_reported"] - 1)
    F["C trailing-year obligations x four-quarter average ratio"] = fc.where(~p["scope_recent"])
    if "gc0_d3" in p:
        F["D no-fit, main customer agencies only (MMS, GEO, CXW)"] = p["gc0_d3"]
    # pooled ridge on the obligations growth at three lags, as gaps to last quarter's growth
    def inputs(pt):
        return pd.DataFrame({"g0_gap": (p[f"g0_d{pt}"] - p["prev_growth"]).clip(-CLIP, CLIP), "g2_gap": (p[f"g2_d{pt}"] - p["prev_growth"]).clip(-CLIP, CLIP),
                             "g4_gap": (p[f"g4_d{pt}"] - p["prev_growth"]).clip(-CLIP, CLIP), "last_change": p["prev_dy"].clip(-CLIP, CLIP),
                             "year_ago_gap": (p["year_ago_growth"] - p["prev_growth"]).clip(-CLIP, CLIP)})
    X = inputs(3)
    in_window = per >= p["first_test"]
    y = (actual - p["prev_growth"]).where(seen & in_window)
    y_all = (actual - p["prev_growth"]).where(in_window)
    imp = []
    test_run = test_all if dh.SHOW_HOLDOUT else pre
    ridge = dh.linear_models()["ridge"]
    NAME_E = "E pooled ridge on obligations growth (lags 0, 2, 4) and last quarter's change"
    NAME_E0 = "E0 the same pooled ridge without obligations (last change, year-ago gap)"
    F[NAME_E] = dh.walk_forward(y, X.where(seen), p["prev_growth"], per, test_run, ridge, min_train_periods=8, keep_importance=imp)
    Xc = X.drop(columns=["g0_gap", "g2_gap", "g4_gap"])
    F[NAME_E0] = dh.walk_forward(y, Xc.where(seen), p["prev_growth"], per, test_run, ridge, min_train_periods=8)
    # for information only: the same two models fitted on every company, including those that failed the first check
    F["Eall (information only) pooled ridge, every company"] = dh.walk_forward(y_all, X, p["prev_growth"], per, test_run, ridge, min_train_periods=8)
    F["Eall0 (information only) the same without obligations"] = dh.walk_forward(y_all, Xc, p["prev_growth"], per, test_run, ridge, min_train_periods=8)
    F["simple: the other simple forecast"] = other
    F = {k: v.where(testable) for k, v in F.items()}

    # ---------------- scoring
    eras = {"before holdout: all": in_pre, "before holdout: outside 2020-23": in_pre & notcov,
            "2016-2019": in_pre & (per < "2020"), "2020-2023": in_pre & ~notcov, "2024 before holdout": in_pre & (per >= "2024")}
    if dh.SHOW_HOLDOUT:
        eras.update({"holdout": in_hold, "all tested": testable & per.isin(test_all), "all tested outside 2020-23": testable & per.isin(test_all) & notcov})
    summ = dh.summarise(F, actual, naive, eras, groups=co)
    summ.to_csv(HERE / "summary.csv", index=False)
    print("\nPooled results (wins/tested, average miss in points, share calling the right side of the simple forecast)")
    print(dh.wide(summ).to_string())
    s_all = summ[(summ["group"] == "ALL")].set_index(["forecaster", "era"])
    print("simple forecast's average miss, pooled:", {e: s_all.loc[(list(F)[0], e), "avg_miss_simple"] for e in eras if (list(F)[0], e) in s_all.index})
    if imp:
        last = pd.DataFrame([d for _, d in imp[-8:]]).mean().round(2).to_dict()
        print("pooled ridge, share of weight by input (average of the last eight fits):", last)

    # ---------------- name the forecaster (before the holdout)
    A = list(F)[0]

    def miss(f, rows):
        return float((f[rows] - actual[rows]).abs().mean())

    def against(base_name, name, r0=None):
        """Average miss of two forecasters on the rows both cover: (base all, name all, base outside 2020-23, name outside)."""
        r = (in_pre if r0 is None else r0) & F[base_name].notna() & F[name].notna()
        return (round(miss(F[base_name], r), 2), round(miss(F[name], r), 2), round(miss(F[base_name], r & notcov), 2), round(miss(F[name], r & notcov), 2), int(r.sum()))
    challengers = [k for k in F if k[0] in "BCE" and not k.startswith(("E0", "Eall"))]
    cmp = {k: against(A, k) for k in challengers}
    rank = sorted(challengers, key=lambda k: cmp[k][1] / cmp[k][0] + cmp[k][3] / cmp[k][2])
    a1, c1, a2, c2, ncommon = cmp[rank[0]]
    named = rank[0] if (c1 <= a1 * (1 - MARGIN) and c2 <= a2 * (1 - MARGIN)) else A
    print("\nchallengers against the no-fit forecaster on the rows both cover (no-fit all, challenger all, no-fit outside 2020-23, challenger outside, rows):")
    for k in rank:
        print("  ", k, cmp[k])
    e_vs_e0 = against(NAME_E0, NAME_E)
    print("what the obligations add inside the pooled model, before the holdout (without, with, without outside 2020-23, with outside, rows):", e_vs_e0)
    print("the same on every company (information only):", against("Eall0 (information only) the same without obligations", "Eall (information only) pooled ridge, every company"))
    dh.frozen_choices(target="year-on-year growth of quarterly revenue (Maximus: U.S. Federal Services segment), percent",
                      harder_simple_forecast={t: v[0] for t, v in harder.items()},
                      first_check_bar=f"best 4-quarter correlation at lags 0-4 >= {SEE_BAR}", companies_seen=[t for t in sees if sees[t]],
                      best_lag_per_company=best_lag, no_fit=f"{A}: before holdout miss {a1} all, {a2} outside 2020-23 (on the {ncommon} rows shared with the best challenger)",
                      best_challenger=f"{rank[0]}: {c1} all, {c2} outside 2020-23", named_forecaster=named,
                      extra_rule="if the named forecaster is the pooled ridge, a company's verdict is skip unless the ridge with obligations has a smaller average miss than the same ridge without them, on all tested quarters and outside 2020-23",
                      ridge="RidgeCV, shrinkage searched inside each training window; inputs capped at +/-50 points; at least 8 earlier calendar quarters",
                      versions_tried="2 simple + A + B (5 lags per company) + C + D + E + E0 + Eall + Eall0 = 14")

    # ---------------- timeline for the named forecaster's input (no-fit versions only)
    tl = []
    for pt in (60, 30, 14, 3):
        if named.startswith("B"):
            f = pd.Series(np.nan, index=p.index)
            for t in COMPANIES:
                f[co == t] = p.loc[co == t, f"g{best_lag[t]}_d{pt}"]
        elif named.startswith("E"):
            f = dh.walk_forward(y, X.where(seen), p["prev_growth"], per, test_run, ridge, min_train_periods=8, X_pred=inputs(pt).where(seen))
        else:
            f = p[f"g0_d{pt}"]
        f = f.where(testable)
        for era, em in eras.items():
            for grp, gm in [("ALL", pd.Series(True, index=p.index))] + [(t, co == t) for t in COMPANIES]:
                s = dh.score(f, actual, naive, em & gm)
                if s:
                    tl.append({"days_before_release": pt, "era": era, "group": grp, **s})
    tl = pd.DataFrame(tl)
    tl.to_csv(HERE / "timeline.csv", index=False)
    print("\nTimeline: the named forecast as it stood N days before the release (pooled): average miss, then share of quarters won")
    print(tl[tl["group"] == "ALL"].pivot(index="days_before_release", columns="era", values="avg_miss").to_string())
    print(tl[tl["group"] == "ALL"].pivot(index="days_before_release", columns="era", values="win_share").to_string())

    # ---------------- verdicts
    out = pd.concat([p[["company", "period_end", "bucket", "release_date", "yoy_growth_pct", "scope_change"]],
                     pd.DataFrame({"simple": naive, **F}).round(3)], axis=1)
    out[testable & (per.isin(test_all) if dh.SHOW_HOLDOUT else per.isin(pre))].to_csv(HERE / "forecasts.csv", index=False)
    sn = summ.set_index(["forecaster", "group", "era"])
    use = {"fc": named}

    def cell(g, e, c):
        return sn.loc[(use["fc"], g, e), c] if (use["fc"], g, e) in sn.index else np.nan
    V, chance = [], 0.0
    for t in ["ALL"] + list(COMPANIES):
        # a company that failed the first check is not covered by the pooled model: its row shows the no-fit forecaster
        use["fc"] = A if (t != "ALL" and not sees[t]) else named
        e_all, e_ex = ("all tested", "all tested outside 2020-23") if dh.SHOW_HOLDOUT else ("before holdout: all", "before holdout: outside 2020-23")
        n, w, m, ms = cell(t, e_all, "n"), cell(t, e_all, "wins"), cell(t, e_all, "avg_miss"), cell(t, e_all, "avg_miss_simple")
        xn, xw, xm, xms = cell(t, e_ex, "n"), cell(t, e_ex, "wins"), cell(t, e_ex, "avg_miss"), cell(t, e_ex, "avg_miss_simple")
        hn, hw, hm, hms = (cell(t, "holdout", c) for c in ("n", "wins", "avg_miss", "avg_miss_simple"))
        better = pd.notna(m) and m < ms and pd.notna(xm) and xm < xms
        hold_ok = pd.notna(hn) and hn >= 4 and hw / hn >= 5 / 8 and hm < hms
        adds = True
        if named.startswith("E"):
            gm = pd.Series(True, index=p.index) if t == "ALL" else (co == t)
            rr = (testable & per.isin(test_all) if dh.SHOW_HOLDOUT else in_pre) & gm
            w0, w1, x0, x1, _ = against(NAME_E0, NAME_E, rr)
            adds = bool(w1 < w0 and x1 < x0)
        if t != "ALL" and not sees[t]:
            v = "skip"
            why = "fails the first check: obligations growth does not track revenue growth at any lag"
        elif pd.isna(n) or n == 0:
            v, why = "not testable", "no tested quarters"
        elif better and not adds:
            v, why = "skip", "beats the simple forecast, but no better than the same model without the obligations data"
        elif n >= 12 and w / n >= 0.7 and better and hold_ok:
            v, why = "worth building", ""
        elif n < 12 and w / n >= 0.7 and better:
            v, why = "promising but too few quarters to trust", ""
        elif better:
            v, why = "build with caution", "smaller average miss with and without 2020-23, but not reliably" + ("" if hold_ok or not dh.SHOW_HOLDOUT else "; does not hold on the holdout")
        else:
            v, why = "skip", "no better than the simple forecast"
        if t != "ALL" and pd.notna(n) and n >= 12:
            chance += float(stats.binom.sf(np.ceil(0.7 * n) - 1, n, 0.5))
        V.append({"company": t, "name": "family (pooled)" if t == "ALL" else COMPANIES[t]["name"], "forecaster": use["fc"],
                  "sees_the_company": "" if t == "ALL" else sees[t], "harder_simple": "" if t == "ALL" else harder[t][0],
                  "best_lag_quarters": "" if t == "ALL" else best_lag[t],
                  "tested": n, "wins": w, "miss": m, "miss_simple": ms, "direction": cell(t, e_all, "direction"),
                  "big_n": cell(t, e_all, "big_n"), "big_wins": cell(t, e_all, "big_wins"), "big_miss": cell(t, e_all, "big_miss"), "big_miss_simple": cell(t, e_all, "big_miss_simple"),
                  "ex_n": xn, "ex_wins": xw, "ex_miss": xm, "ex_miss_simple": xms,
                  "hold_n": hn, "hold_wins": hw, "hold_miss": hm, "hold_miss_simple": hms, "verdict": v, "why": why})
    V = pd.DataFrame(V)
    V.to_csv(HERE / "verdicts.csv", index=False)
    print("\nVerdicts for the named forecaster:", named)
    print(V.drop(columns=["forecaster", "name", "harder_simple"]).to_string())
    print(f"companies expected to win 70% of quarters by chance alone: {chance:.2f} of {int((V['tested'] >= 12).sum()) - 1}")
    # every forecaster by company, compact
    for t in COMPANIES:
        print("\n", t, COMPANIES[t]["name"])
        print(dh.wide(summ, group=t).to_string())
    if dh.SHOW_HOLDOUT:
        print("\nholdout, the other simple forecast against the harder one (pooled):", dh.score(other.where(testable), actual, naive, in_hold))


if __name__ == "__main__":
    main()
