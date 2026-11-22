"""Deep test, Cheniere Energy: does the US government's cargo list forecast the LNG volume Cheniere reports?

Run:  .venv/Scripts/python -I studies/c_cheniere/analyse.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/c_cheniere/analyse.py                (scores the holdout once)

Reads features.csv and monthly.csv (see build.py) and scope_changes.csv (make_scope.py).
Main figure: year-on-year growth of quarterly LNG exported in TBtu (%). Second figure: number of cargoes.

Fixed before any results (see deep_results.md):
  tested quarters   Q1 2018 on (growth against 2016 is a start-up from nothing)
  simple forecasts  same growth as last quarter / same level as last quarter / same as a year ago; the hardest
                    one on quarters before the holdout is the one to beat; the others are reported too
  forecasters       (1) solo = official months public before the release, scaled to the quarter by days, x last quarter's ratio
                    (2) the same x four-quarter average ratio
                    (3) blend = official months + PortWatch tanker calls for the days after them, x last ratio.
                        After the first check (and before the holdout was scored) the Corpus Christi port count was
                        dropped: the main blend uses Sabine Pass port calls for Sabine Pass and Corpus Christi's own
                        recent rate; the both-ports version is kept for information
                    (4) PortWatch alone x last quarter's ratio (Sabine Pass port; both ports for information);
                        and PortWatch growth applied to last year's figure
                    (5) growth of the official public months against the same months a year earlier, applied to last year's figure
                    (6) ridge on the forecasts above plus last quarter's growth (12 quarters of training at least),
                        and the same ridge without the free data
                    (7) the latest three public official months, whatever quarter they fall in, x last ratio
  views             all tested quarters; outside 2020-2023; 2024 on; quarters with no new production unit
  holdout           last eight quarters, scored once. Named: solo, unless another beats it by 5% of the miss on both
                    views before the holdout (all, and outside 2020-23); four-quarter ratio if the ratio moved over 5% a quarter
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh  # noqa: E402

pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
SOLO, SMOOTH = "solo: official months x last ratio", "official months x 4-quarter ratio"
BLEND = "blend: official months + PortWatch (Sabine Pass port) days"
FC = {SOLO: "f_solo", SMOOTH: "f_ratio4", BLEND: "f_blend", "blend with both ports (as first designed)": "f_blend_both",
      "PortWatch alone (Sabine Pass port) x last ratio": "f_pw", "PortWatch alone, both ports x last ratio": "f_pw_both",
      "PortWatch (Sabine Pass port) growth on last year's figure": "f_pw_growth", "official growth on last year's figure": "f_growth",
      "latest three public months x last ratio": "f_last3"}
PW_NAMES = [BLEND, "PortWatch alone (Sabine Pass port) x last ratio", "PortWatch (Sabine Pass port) growth on last year's figure"]
PW_BOTH = ["blend with both ports (as first designed)", "PortWatch alone, both ports x last ratio"]   # Corpus Christi port failed the first check
MARGIN = 0.05
FIRST = "2018-03-31"
UNIT = {"tbtu": "TBtu", "cargoes": "cargoes"}


def verdict(n, w, miss, base, exn, exw, exmiss, exbase, hn, hw, hmiss, hbase):
    if n == 0:
        return "not testable"
    better = miss < base and (exn == 0 or exmiss < exbase)
    if n < 12:
        return "promising but too few quarters to trust" if better and (hn == 0 or hmiss < hbase) else "skip"
    hold_ok = hn > 0 and hw >= np.ceil(hn * 5 / 8) and hmiss < hbase
    if better and w / n >= 0.7 and (exn == 0 or exw / exn >= 0.7) and hold_ok:
        return "worth building"
    if better and (hn == 0 or hmiss < hbase):
        return "build with caution"
    return "skip"


def sees(F0, M, lim):
    """Each candidate count against the reported figure, on full quarters (hindsight; before `lim`)."""
    Mq = M.resample(pd.offsets.QuarterEnd()).sum(min_count=3)
    R = F0.set_index("period_end")
    R = R[R.index < lim]
    cands = [("Official cargo list, volume (million cubic feet)", "doe_mmcf", "tbtu"), ("Official cargo list, cargo count", "doe_cargoes", "cargoes"),
             ("EIA by point of exit, volume", "eia_mmcf", "tbtu"),
             ("PortWatch tanker calls, Sabine Pass + Corpus Christi ports", "pw_calls", "cargoes"),
             ("PortWatch tanker calls, Sabine Pass port only", "pw_calls_sabine", "cargoes"),
             ("PortWatch tanker calls, Corpus Christi port only", "pw_calls_corpus", "cargoes"),
             ("PortWatch tanker export tonnes, both ports", "pw_tonnes", "tbtu"),
             ("PortWatch tanker export tonnes, Sabine Pass port only", "pw_tonnes_sabine", "tbtu")]
    rows = []
    for label, col, tgt in cands:
        s = Mq[col].reindex(R.index)
        s = s[(s > 0) & s.notna()]
        if col.startswith("pw"):
            s = s[s.index >= "2019-03-31"]
        y = R[tgt].reindex(s.index)
        ratio = y / s
        step = np.log(ratio).diff()[ratio.index.to_series().diff().dt.days.between(85, 95)]
        qoq_y, qoq_s = y.pct_change() * 100, s.pct_change() * 100
        yy = pd.DataFrame({"y": y / y.shift(4) - 1, "s": s / s.shift(4) - 1}).dropna() * 100
        d = yy.diff().dropna()
        rows.append({"candidate": label, "against": UNIT[tgt], "quarters": len(s), "ratio_median": round(float(ratio.median()), 4),
                     "ratio_first": round(float(ratio.iloc[0]), 4), "ratio_last": round(float(ratio.iloc[-1]), 4),
                     "ratio_move_per_quarter_pct": round(float(step.abs().median() * 100), 2),
                     "ratio_move_per_quarter_mean_pct": round(float(step.abs().mean() * 100), 2),
                     "typical_quarterly_change_of_figure_pct": round(float(qoq_y.abs().median()), 1),
                     "typical_yoy_growth_pts": round(float(yy.y.abs().median()), 1) if len(yy) else np.nan,
                     "corr_quarterly_changes": round(float(qoq_y.corr(qoq_s)), 2),
                     "corr_yoy_growth": round(float(yy.y.corr(yy.s)), 2) if len(yy) > 3 else np.nan,
                     "corr_change_in_growth": round(float(d.y.corr(d.s)), 2) if len(d) > 3 else np.nan})
    S = pd.DataFrame(rows)
    # monthly: PortWatch against the official cargo count, by terminal (does the port count see the terminal at all?)
    mm = M[(M.index >= "2019-01-31") & (M.index < lim)]
    mon = {"Sabine Pass port calls v Sabine Pass cargoes": (mm.pw_calls_sabine, mm.doe_cargoes_spl),
           "Corpus Christi port calls v Corpus Christi cargoes": (mm.pw_calls_corpus, mm.doe_cargoes_ccl),
           "Port Aransas port calls v Corpus Christi cargoes": (mm.pw_calls_aransas, mm.doe_cargoes_ccl)}
    print("\nMonthly check, PortWatch port against the terminal's official cargo count (2019 on):")
    for k, (a, b) in mon.items():
        ok = b > 0
        print(f"  {k:52s} calls per cargo: median {float((a[ok] / b[ok]).median()):.2f}; correlation of levels {a[ok].corr(b[ok]):.2f}, "
              f"of monthly changes {a[ok].diff().corr(b[ok].diff()):.2f} (n={int(ok.sum())})")
    return S


def main():
    f = pd.read_csv(HERE / "features.csv", parse_dates=["period_end", "release_date", "asof"])
    M = pd.read_csv(HERE / "monthly.csv", parse_dates=["month"]).set_index("month")
    sc = pd.read_csv(HERE / "scope_changes.csv", parse_dates=["period_end"])
    H = {h: g.sort_values("period_end").reset_index(drop=True) for h, g in f.groupby("h")}
    m = H[0]
    per = m.period_end.dt.strftime("%Y-%m-%d")
    tested = (per >= FIRST) & m.tbtu_year_ago.notna()
    test_all = sorted(per[tested])
    pre, hold = dh.split_holdout(test_all)
    in_pre, in_hold = per.isin(pre), per.isin(hold)
    nc = dh.not_covid(per)
    allm = (in_pre | in_hold) if dh.SHOW_HOLDOUT else in_pre
    newq = set()
    for q in sc[sc.kind == "new_unit"].period_end:
        newq |= {(q + pd.offsets.QuarterEnd(k)).strftime("%Y-%m-%d") for k in range(0, 5)}
    no_new = ~per.isin(newq)
    print(f"Tested quarters {test_all[0]} to {test_all[-1]} ({len(test_all)}); before holdout {len(pre)}; holdout {hold[0]} to {hold[-1]}")
    print("Quarters with no new unit in the quarter or the four before it:", int((no_new & in_pre).sum()), "before the holdout,",
          int((no_new & in_hold).sum()), "in it")
    lim = pd.Timestamp("2999-01-01") if dh.SHOW_HOLDOUT else pd.Timestamp(hold[0])

    # ------------------------------------------------ first check
    S = sees(m, M, lim)
    S.to_csv(HERE / "sees_company.csv", index=False)
    print("\n=== Does each count see the company? (ratio = reported figure / count, full quarters) ===")
    print(S.to_string(index=False))
    pw_ok = bool(S[S.candidate.str.startswith("PortWatch tanker calls, Sabine Pass port only")].corr_quarterly_changes.iloc[0] >= 0.5)
    cc_ok = bool(S[S.candidate.str.startswith("PortWatch tanker calls, Corpus Christi port only")].corr_quarterly_changes.iloc[0] >= 0.5)
    print("Check (correlation of quarterly changes at least 0.5): Sabine Pass port", pw_ok, "| Corpus Christi port", cc_ok,
          "-> forecasters using a port that fails are shown for information and cannot be named or enter the ridge")

    summaries, verdicts, timeline, fout = [], [], [], {}
    for tgt in ("tbtu", "cargoes"):
        ya = m[f"{tgt}_year_ago"]
        g = lambda s: (s / ya - 1) * 100
        actual = g(m[tgt]).where(tested)
        simple = {"same growth as last quarter": (m[f"{tgt}_last_q"] / m[f"{tgt}_last_q_year_ago"] - 1) * 100,
                  "same level as last quarter": g(m[f"{tgt}_last_q"]), "same as a year ago": pd.Series(0.0, index=m.index)}
        nm, naive, miss_s = dh.harder_naive(actual, simple, in_pre & actual.notna())
        print(f"\n################ Figure: LNG exported, {UNIT[tgt]} ################")
        print("Simple forecasts before the holdout (average miss, points of growth):", {k: round(v, 2) for k, v in miss_s.items()}, "->", nm)
        F = {k: g(m[f"{tgt}_{v}"]).where(tested) for k, v in FC.items()}
        # (6) ridge on the no-fit forecasts that passed the check, plus last quarter's growth; and without the free data
        if tgt == "tbtu":
            cols = [SOLO, "official growth on last year's figure", "latest three public months x last ratio"] + (PW_NAMES[:1] if pw_ok else [])
            X = pd.DataFrame({k: F[k] for k in cols})
            X["last quarter's growth"] = simple["same growth as last quarter"]
            X["last quarter's level"] = simple["same level as last quarter"]
            zero = pd.Series(0.0, index=m.index)
            imp = []
            run = [p for p in test_all if (p in pre or dh.SHOW_HOLDOUT)]
            F["ridge on the forecasts + last quarter"] = dh.walk_forward(actual, X, zero, per, run, dh.linear_models()["ridge"], min_train_periods=12, keep_importance=imp)
            F["ridge without the free data"] = dh.walk_forward(actual, X[["last quarter's growth", "last quarter's level"]], zero, per, run,
                                                               dh.linear_models()["ridge"], min_train_periods=12)
            if imp:
                print("Ridge weights (share of weight, average over fits):", pd.DataFrame([i for _, i in imp]).mean().round(2).to_dict())
        eras = {"all tested": allm, "before holdout": in_pre, "outside 2020-23": allm & nc, "outside 2020-23 before holdout": in_pre & nc,
                "2020-23": allm & ~nc, "2024 on": allm & (per >= "2024"), "no new unit": allm & no_new,
                "2018-19": allm & (per < "2020")}
        if dh.SHOW_HOLDOUT:
            eras["holdout"] = in_hold
            eras["holdout, no new unit"] = in_hold & no_new
        others = {f"simple: {k}": v.where(tested) for k, v in simple.items()}
        Sm = dh.summarise({**others, **F}, actual, naive, eras)
        # the miss in levels (TBtu or cargoes): growth points x last year's figure
        lv = []
        for name, fc in {**others, **F}.items():
            for era, em in eras.items():
                r = em & fc.notna() & actual.notna()
                if r.sum():
                    lv.append({"forecaster": name, "era": era, "miss_level": round(float(((fc - actual).abs() * ya / 100)[r].mean()), 1),
                               "miss_level_pct_of_figure": round(float(((fc - actual).abs() * ya / m[tgt])[r].mean()), 2)})
        Sm = Sm.merge(pd.DataFrame(lv), on=["forecaster", "era"], how="left")
        V = dh.summarise(F, actual, F[SOLO], eras)
        Sm = Sm.merge(V[["forecaster", "era", "wins", "avg_miss_simple"]].rename(columns={"wins": "wins_v_solo", "avg_miss_simple": "avg_miss_solo"}),
                      on=["forecaster", "era"], how="left")
        Sm.insert(0, "figure", UNIT[tgt])
        Sm.insert(1, "simple_forecast_to_beat", nm)
        summaries.append(Sm)
        show = ["before holdout", "outside 2020-23 before holdout"] + (["holdout", "all tested", "outside 2020-23", "2024 on"] if dh.SHOW_HOLDOUT else ["2020-23", "no new unit"])
        print("\n=== wins against the simple forecast / quarters, average miss (points of growth), direction ===")
        print(dh.wide(Sm, "ALL", show).to_string())
        if dh.SHOW_HOLDOUT:
            print(dh.wide(Sm, "ALL", ["2020-23", "2018-19", "no new unit", "holdout, no new unit"]).to_string())
        lvw = Sm.pivot(index="forecaster", columns="era", values="miss_level").reindex(list(dict.fromkeys(Sm.forecaster)))
        print(f"\n=== average miss in {UNIT[tgt]} ===")
        print(lvw[[c for c in show if c in lvw]].to_string())

        # ------------------------------------------------ naming (before the holdout)
        def miss(name, mask):
            r = mask & F[name].notna() & actual.notna()
            return float((F[name] - actual)[r].abs().mean()) if r.sum() else np.nan

        row = S[S.candidate.str.startswith("Official cargo list") & (S.against == UNIT[tgt])].iloc[0]
        default = SMOOTH if row.ratio_move_per_quarter_pct > 5 else SOLO
        b_all, b_ex = miss(default, in_pre), miss(default, in_pre & nc)
        n_d = int((in_pre & F[default].notna() & actual.notna()).sum())
        best = (default, 2.0)
        print("\nNaming, before the holdout (average miss: all, outside 2020-23):")
        for k in F:
            a, e = miss(k, in_pre), miss(k, in_pre & nc)
            n_k = int((in_pre & F[k].notna() & actual.notna()).sum())
            allowed = (k not in PW_NAMES or pw_ok) and (k not in PW_BOTH or (pw_ok and cc_ok))
            good = k != default and allowed and n_k >= 12 and a < b_all * (1 - MARGIN) and e < b_ex * (1 - MARGIN)
            # a challenger is compared with the default on the quarters both have
            if good and n_k < n_d:
                both = in_pre & F[k].notna() & F[default].notna()
                good = miss(k, both) < miss(default, both) * (1 - MARGIN) and miss(k, both & nc) < miss(default, both & nc) * (1 - MARGIN)
            print(f"  {k:58s} {a:6.2f} (n={n_k})  {e:6.2f}  {'beats the default by 5% on both' if good else ''}")
            if good and a / b_all + e / b_ex < best[1]:
                best = (k, a / b_all + e / b_ex)
        named = best[0]
        dh.frozen_choices(figure=f"year-on-year growth of quarterly LNG exported ({UNIT[tgt]})", simple_forecast=nm, default=default, named=named,
                          rule="solo (4-quarter ratio if the ratio moved over 5% a quarter); a challenger must beat it by 5% on both views with 12 quarters before the holdout",
                          holdout=f"{hold[0]} to {hold[-1]}", fitted_models="ridge only (shrinkage chosen inside each training window)",
                          publication_rule="DOE month public on its printed date, else 15th of month+3 (to Aug 2023) or 25th of month+2; PortWatch day + 11")

        # ------------------------------------------------ verdict rows
        blank = {"n": 0, "wins": 0, "avg_miss": np.nan, "avg_miss_simple": np.nan, "direction": np.nan, "big_n": 0, "big_wins": 0}
        for tag, name in (("named", named), ("solo", SOLO)):
            a = dh.score(F[name], actual, naive, allm) or blank
            e = dh.score(F[name], actual, naive, allm & nc) or blank
            r24 = dh.score(F[name], actual, naive, allm & (per >= "2024")) or blank
            nn = dh.score(F[name], actual, naive, allm & no_new) or blank
            hh = (dh.score(F[name], actual, naive, in_hold) if dh.SHOW_HOLDOUT else None) or blank
            verdicts.append({"figure": UNIT[tgt], "which": tag, "forecaster": name, "simple": nm, "tested": a["n"], "wins": a["wins"], "miss": a["avg_miss"],
                             "miss_simple": a["avg_miss_simple"], "direction": a["direction"], "big_n": a["big_n"], "big_wins": a["big_wins"],
                             "ex_n": e["n"], "ex_wins": e["wins"], "ex_miss": e["avg_miss"], "ex_miss_simple": e["avg_miss_simple"],
                             "n24": r24["n"], "wins24": r24["wins"], "miss24": r24["avg_miss"], "miss24_simple": r24["avg_miss_simple"],
                             "nonew_n": nn["n"], "nonew_wins": nn["wins"], "nonew_miss": nn["avg_miss"], "nonew_miss_simple": nn["avg_miss_simple"],
                             "hold_n": hh["n"], "hold_wins": hh["wins"], "hold_miss": hh["avg_miss"], "hold_miss_simple": hh["avg_miss_simple"],
                             "hold_direction": hh["direction"],
                             "verdict": verdict(a["n"], a["wins"], a["avg_miss"], a["avg_miss_simple"], e["n"], e["wins"], e["avg_miss"], e["avg_miss_simple"],
                                                hh["n"], hh["wins"], hh["avg_miss"], hh["avg_miss_simple"])})

        # reporting only (added after the holdout run; no choice depends on it): the named forecaster against each simple forecast
        for sname, sf in simple.items():
            parts = []
            for era in ("all tested", "outside 2020-23", "2024 on", "no new unit") + (("holdout",) if dh.SHOW_HOLDOUT else ()):
                s_ = dh.score(F[named], actual, sf.where(tested), eras[era])
                if s_:
                    parts.append(f"{era} {s_['wins']}/{s_['n']}, {s_['avg_miss']} v {s_['avg_miss_simple']}")
            print(f"  {named} against '{sname}': " + "; ".join(parts))
        from scipy.stats import binom
        a_ = dh.score(F[named], actual, naive, allm)
        print(f"  chance of at least {a_['wins']} wins in {a_['n']} coin tosses: {1 - binom.cdf(a_['wins'] - 1, a_['n'], 0.5):.3f}")

        # ------------------------------------------------ timeline
        for h in sorted(H, reverse=True):
            for name in dict.fromkeys([named, SOLO, BLEND, "PortWatch alone (Sabine Pass port) x last ratio", "latest three public months x last ratio"]):
                fc = ((H[h][f"{tgt}_{FC[name]}"] / ya - 1) * 100).where(tested)
                for era, em in {"before holdout": in_pre, **({"holdout": in_hold, "all tested": allm, "2024 on": allm & (per >= "2024")} if dh.SHOW_HOLDOUT else {})}.items():
                    s = dh.score(fc, actual, naive, em)
                    if s:
                        timeline.append({"figure": UNIT[tgt], "forecaster": name, "days_before": h, "era": era, "n": s["n"], "wins": s["wins"],
                                         "avg_miss": s["avg_miss"], "avg_miss_simple": s["avg_miss_simple"],
                                         "official_months_public": round(float(H[h].doe_months_public[em].mean()), 2),
                                         "portwatch_days_public": round(float(H[h].pw_days_public[em & (per >= '2019-06')].mean()), 0)})
        fo = pd.DataFrame({"period_end": per, "release_date": m.release_date.dt.date, "official_months_public": m.doe_months_public,
                           "actual_level": m[tgt], "actual_growth": actual, "simple": naive, **F})
        fout[tgt] = fo[allm].round(2)
        fout[tgt].to_csv(HERE / f"forecasts_{tgt}.csv", index=False)

    pd.concat(summaries).to_csv(HERE / "deep_summary.csv", index=False)
    Vd = pd.DataFrame(verdicts)
    Vd.to_csv(HERE / "verdicts.csv", index=False)
    print("\n=== Named forecasters and solo ===")
    print(Vd.drop(columns="forecaster").T.to_string())
    T = pd.DataFrame(timeline)
    T.to_csv(HERE / "timeline.csv", index=False)
    print("\n=== Timeline: forecasts by days before the release (TBtu) ===")
    print(T[T.figure == "TBtu"].drop(columns="figure").to_string(index=False))
    rel = m[allm & tested]
    lead = (rel.release_date - pd.to_datetime(rel.doe_last_month_public)).dt.days
    era2 = np.where(rel.period_end >= "2023-10-01", "Q4 2023 on", "to Q3 2023")
    print("\nLead: days from the newest official month used to the release:", lead.groupby(era2).agg(["median", "min", "max", "count"]).to_dict("index"))
    print("Official months public at release:", rel.doe_months_public.groupby(era2).mean().round(2).to_dict())
    print("Days from quarter end to release: median", int((rel.release_date - rel.period_end).dt.days.median()))
    print("\nForecasts, TBtu (growth, points):")
    print(fout["tbtu"].drop(columns=["release_date"]).to_string(index=False))


if __name__ == "__main__":
    main()
