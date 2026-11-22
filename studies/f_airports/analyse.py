"""Deep test, airports: do daily flight counts forecast the monthly passengers airport operators report?

Run:  .venv/Scripts/python -I studies/f_airports/analyse.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/f_airports/analyse.py                (scores the holdout once)

Reads features.csv (see features.py). Figure: year-on-year growth of monthly passengers (%).

Fixed before any results (see deep_results.md):
  simple forecasts  same growth as last month / same as a year ago; per operator, the harder one on months before the
                    holdout and outside 2020-2023
  forecasters       solo (flights x last month's passengers per flight); seasonal (flight growth x recent trend in
                    passengers per flight); twelve-month average ratio; flight growth alone; pooled ridge on
                    flight growth, ratio trend and last month's growth (fitted on all earlier months, and again without
                    2020-2023); script-only (Eurocontrol's monthly file: last month's flight growth)
  views             all tested months; outside 2020-2023 (the main one)
  holdout           each operator's last 12 months, scored once. Named per operator: solo, unless another forecaster
                    beats it by 5% of the miss on both views before the holdout
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh  # noqa: E402

pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
NAMES = {"aena": "Aena (Spanish network)", "athens": "Athens International Airport", "fraport": "Fraport (Frankfurt)",
         "vienna": "Flughafen Wien (Vienna)", "zurich": "Flughafen Zuerich", "copenhagen": "Copenhagen Airports", "adp": "Aeroports de Paris (CDG + Orly)"}
SOLO, SEAS, AVG, FLT, SCRIPT = "solo: flights x last month's ratio", "seasonal: flight growth x ratio trend", "flights x 12-month ratio", \
    "flight growth alone", "script-only: last month's flight growth x ratio trend"
RIDGE, RIDGE_X = "pooled ridge", "pooled ridge fitted without 2020-23"
FC = {SOLO: "f_solo", SEAS: "f_seasonal", AVG: "f_avg12", FLT: "f_flights"}
XCOLS = ["x_flight_growth", "x_ratio_trend", "x_last_growth"]
HOLD, MARGIN = 12, 0.05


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


def ridge(m, per, tests, train_mask=None, X_pred=None):
    y = m.y_log_growth
    f = dh.walk_forward(y, m[XCOLS], pd.Series(0.0, index=m.index), per, tests, dh.linear_models()["ridge"], train_mask=train_mask,
                        min_train_periods=12, X_pred=X_pred)
    return (np.exp(f / 100) - 1) * 100


def main():
    f = pd.read_csv(HERE / "features.csv", parse_dates=["period_end", "release_date", "asof"])
    H = {h: g.sort_values(["period_end", "operator"]).reset_index(drop=True) for h, g in f.groupby("h")}
    m = H[1]
    per, comp, actual = m.period_end.dt.strftime("%Y-%m-%d"), m.operator, m.growth
    OPS = sorted(comp.unique())
    zero = pd.Series(0.0, index=m.index)
    tested = actual.notna() & m.f_solo.notna() & m.f_seasonal.notna() & m.last_growth.notna()
    in_hold = pd.Series(False, index=m.index)
    for c in OPS:
        idx = m.index[tested & (comp == c)]
        in_hold[idx[-HOLD:]] = True
    in_pre = tested & ~in_hold
    nc = dh.not_covid(per)
    print("Tested months per operator (before holdout / holdout / holdout window):")
    for c in OPS:
        hp = per[in_hold & (comp == c)]
        print(f"  {c:11s} {int((in_pre & (comp == c)).sum()):4d} / {int((in_hold & (comp == c)).sum())}   {hp.min()[:7]} to {hp.max()[:7]};"
              f" outside 2020-23 before holdout: {int((in_pre & nc & (comp == c)).sum())}")
    vis = tested if dh.SHOW_HOLDOUT else in_pre           # rows this run may look at

    # ------------------------------------------------ first check: do flights see the passengers?
    rows = []
    for c in OPS:
        g = m[(comp == c) & vis].set_index("period_end")
        g_nc = g[~g.index.year.isin([2020, 2021, 2022, 2023])]
        r = g.pax_per_flight
        ry = pd.Series({q: (r[q] / r[q - pd.offsets.MonthEnd(12)] - 1) * 100 for q in r.index if q - pd.offsets.MonthEnd(12) in r.index})
        ry_nc = ry[~ry.index.year.isin([2020, 2021, 2022, 2023])]
        step = pd.Series({q: ry[q] - ry[q - pd.offsets.MonthEnd(1)] for q in ry.index if q - pd.offsets.MonthEnd(1) in ry.index})
        step_nc = step[~step.index.year.isin([2020, 2021, 2022, 2023])]
        mm = pd.Series({q: abs(np.log(r[q] / r[q - pd.offsets.MonthEnd(1)])) * 100 for q in r.index if q - pd.offsets.MonthEnd(1) in r.index})
        seas = g[g.index.year.isin([2017, 2018, 2019])].groupby(lambda q: q.month).pax_per_flight.mean()
        gs = g_nc.growth
        dg = pd.DataFrame({"p": g_nc.growth.diff(), "f": g_nc.f_flights.diff()}).dropna()
        y1, y2 = r[r.index.year == 2017].mean(), r[r.index.year == r.index.year.max() - 1].mean()
        rows.append({"operator": c, "months": len(g), "pax_per_flight_2017": round(y1, 1), f"pax_per_flight_{r.index.year.max() - 1}": round(y2, 1),
                     "drift_pct": round((y2 / y1 - 1) * 100, 1), "seasonal_swing_pct_2017_19": round((seas.max() / seas.min() - 1) * 100, 1),
                     "ratio_move_month_to_month_pct": round(float(mm[~mm.index.year.isin([2020, 2021, 2022, 2023])].median()), 1),
                     "ratio_yoy_change_typical_pts": round(float(ry_nc.abs().median()), 1),
                     "ratio_yoy_change_moves_per_month_pts": round(float(step_nc.abs().median()), 2),
                     "passenger_growth_typical_pts": round(float(gs.abs().median()), 1),
                     "passenger_growth_changes_per_month_pts": round(float(gs.diff().abs().median()), 2),
                     "corr_growth_outside_2020_23": round(float(g_nc.growth.corr(g_nc.f_flights)), 2),
                     "corr_changes_outside_2020_23": round(float(dg.p.corr(dg.f)), 2),
                     "corr_growth_all": round(float(g.growth.corr(g.f_flights)), 2)})
    sees = pd.DataFrame(rows)
    sees.to_csv(HERE / "sees_company.csv", index=False)
    print("\n=== Do flights see the passengers? (full months; 'ratio' = passengers per flight) ===")
    print(sees.T.to_string())

    # ------------------------------------------------ simple forecasts and forecasters
    naive, other, nname = pd.Series(np.nan, index=m.index), pd.Series(np.nan, index=m.index), {}
    for c in OPS:
        cm = comp == c
        nm, _, miss_c = dh.harder_naive(actual, {"same growth as last month": m.last_growth, "same as a year ago": zero}, in_pre & nc & cm)
        _, _, miss_all = dh.harder_naive(actual, {"same growth as last month": m.last_growth, "same as a year ago": zero}, in_pre & cm)
        nname[c] = nm
        naive[cm] = (m.last_growth if nm.startswith("same growth") else zero)[cm]
        other[cm] = (zero if nm.startswith("same growth") else m.last_growth)[cm]
        print(f"Simple forecasts before the holdout, {c}: outside 2020-23 {({k: round(v, 2) for k, v in miss_c.items()})}; "
              f"all months {({k: round(v, 1) for k, v in miss_all.items()})} -> {nm}")
    tests = sorted(per[tested].unique())
    F = {k: m[v].where(tested) for k, v in FC.items()}
    F[RIDGE] = ridge(m, per, tests).where(tested)
    F[RIDGE_X] = ridge(m, per, tests, train_mask=nc).where(tested)
    F[SCRIPT] = m.f_script.where(tested)
    post = per >= "2024-01-01"
    eras = {"all tested": vis, "before holdout": in_pre, "outside 2020-23": vis & nc, "outside 2020-23 before holdout": in_pre & nc,
            "2017-19": vis & (per < "2020-01-01"), "2020-23": vis & ~nc, "2024 on before holdout": in_pre & post}
    if dh.SHOW_HOLDOUT:
        eras["holdout"] = in_hold
    simple = {"simple: the harder one for each operator": naive, "simple (the other one)": other}
    S = dh.summarise({**simple, **F}, actual, naive, eras, comp)
    V = dh.summarise(F, actual, F[SOLO], eras, comp)
    S = S.merge(V[["forecaster", "era", "group", "wins", "avg_miss_simple"]].rename(columns={"wins": "wins_v_solo", "avg_miss_simple": "avg_miss_solo"}),
                on=["forecaster", "era", "group"], how="left")
    S.to_csv(HERE / "summary.csv", index=False)
    show = ["outside 2020-23 before holdout", "before holdout", "2017-19", "2024 on before holdout"] + (["holdout", "outside 2020-23", "all tested"] if dh.SHOW_HOLDOUT else [])
    for g in ["ALL"] + OPS:
        print(f"\n=== {NAMES.get(g, 'All operators')}: wins against the simple forecast / months, average miss, direction ===")
        print(dh.wide(S, g, show).to_string())

    # ------------------------------------------------ naming (before the holdout), per operator
    def miss(name, mask):
        r = mask & F[name].notna() & actual.notna()
        return float((F[name] - actual)[r].abs().mean()) if r.sum() else np.nan

    named = {}
    print("\n=== Naming (before the holdout): average miss, all months and outside 2020-23 ===")
    for c in OPS:
        cm = comp == c
        b_all, b_ex = miss(SOLO, in_pre & cm), miss(SOLO, in_pre & nc & cm)
        best = (SOLO, 2.0)
        for k in F:
            if k == SCRIPT:
                continue
            a, e = miss(k, in_pre & cm), miss(k, in_pre & nc & cm)
            good = k != SOLO and a < b_all * (1 - MARGIN) and e < b_ex * (1 - MARGIN)
            print(f"  {c:11s} {k:42s} all {a:7.2f}  outside 2020-23 {e:5.2f}  {'beats solo by 5% on both' if good else ''}")
            if good and a / b_all + e / b_ex < best[1]:
                best = (k, a / b_all + e / b_ex)
        named[c] = best[0]
        print(f"  -> {c}: named {best[0]}")
    print("Challenger declared before the holdout, for every operator, NOT counted under the rule:", SEAS)
    print("  (it beat solo by far more than 5% outside 2020-23 at all seven operators; inside 2020-23 percentage growth ran to")
    print("   thousands of percent and that view alone kept it from being named)")
    dh.frozen_choices(target="year-on-year growth of monthly passengers", simple_forecast=nname, named=named, script_only_forecaster=SCRIPT,
                      rule="solo unless another forecaster beats it by 5% of the miss on both views before the holdout",
                      holdout="each operator's last 12 months", fitted_models="pooled ridge only (shrinkage chosen inside each training window)",
                      ridge_inputs=XCOLS)

    # ------------------------------------------------ verdicts
    rows = []
    blank = {"n": 0, "wins": 0, "avg_miss": np.nan, "avg_miss_simple": np.nan, "direction": np.nan, "big_n": 0, "big_wins": 0}
    for c in OPS:
        cm = comp == c
        for tag, name in (("named", named[c]), ("solo", SOLO), ("challenger", SEAS), ("script-only", SCRIPT)):
            a = dh.score(F[name], actual, naive, vis & cm) or blank
            e = dh.score(F[name], actual, naive, vis & nc & cm) or blank
            hh = (dh.score(F[name], actual, naive, in_hold & cm) if dh.SHOW_HOLDOUT else None) or blank
            ho = (dh.score(F[name], actual, other, in_hold & cm) if dh.SHOW_HOLDOUT else None) or blank
            rows.append({"operator": c, "which": tag, "forecaster": name, "tested": a["n"], "wins": a["wins"], "miss": a["avg_miss"],
                         "miss_simple": a["avg_miss_simple"], "ex_n": e["n"], "ex_wins": e["wins"], "ex_miss": e["avg_miss"],
                         "ex_miss_simple": e["avg_miss_simple"], "ex_direction": e["direction"], "ex_big_n": e["big_n"], "ex_big_wins": e["big_wins"],
                         "hold_n": hh["n"], "hold_wins": hh["wins"], "hold_miss": hh["avg_miss"], "hold_miss_simple": hh["avg_miss_simple"],
                         "hold_direction": hh["direction"], "hold_wins_v_other_simple": ho["wins"], "hold_miss_other_simple": ho["avg_miss_simple"],
                         "verdict": verdict(a["n"], a["wins"], a["avg_miss"], a["avg_miss_simple"], e["n"], e["wins"], e["avg_miss"], e["avg_miss_simple"],
                                            hh["n"], hh["wins"], hh["avg_miss"], hh["avg_miss_simple"])})
    Vd = pd.DataFrame(rows)
    Vd.to_csv(HERE / "verdicts.csv", index=False)
    print("\n=== Named, solo and script-only forecasters ===")
    print(Vd.drop(columns="forecaster").to_string(index=False))
    from scipy.stats import binom
    nr = [r for r in rows if r["which"] == "named"]
    ch = sum((1 - binom.cdf(int(np.ceil(0.7 * r["ex_n"])) - 1, r["ex_n"], 0.5)) * (1 - binom.cdf(7, HOLD, 0.5)) for r in nr)
    print(f"Operators expected to clear the win-count bars by chance: {ch:.3f} of {len(nr)}")

    # ------------------------------------------------ timeline: the named forecast by days before the release
    tl = []
    for h in sorted(H, reverse=True):
        for c in OPS:
            cm = comp == c
            for which, name in (("named", named[c]), ("challenger", SEAS)):
                if name in FC:
                    fc = H[h][FC[name]]
                else:
                    fc = ridge(m, per, tests, train_mask=nc if name == RIDGE_X else None, X_pred=H[h][XCOLS])
                fc = fc.where(tested)
                for era, em in {"outside 2020-23 before holdout": in_pre & nc, **({"holdout": in_hold, "outside 2020-23": vis & nc} if dh.SHOW_HOLDOUT else {})}.items():
                    sc = dh.score(fc, actual, naive, em & cm)
                    if sc:
                        tl.append({"operator": c, "which": which, "days_before": h, "era": era, "n": sc["n"], "wins": sc["wins"], "avg_miss": sc["avg_miss"],
                                   "avg_miss_simple": sc["avg_miss_simple"], "share_of_month_public": round(float(H[h].share_of_month_public[em & cm].median()), 2)})
    T = pd.DataFrame(tl)
    T.to_csv(HERE / "timeline.csv", index=False)
    print("\n=== Timeline by days before the release: average miss (simple = the simple forecast; share = part of the month countable) ===")
    for era in ["outside 2020-23 before holdout"] + (["outside 2020-23", "holdout"] if dh.SHOW_HOLDOUT else []):
        for which in ("named", "challenger"):
            t = T[(T.era == era) & (T.which == which)]
            print(f"-- {which}, {era}")
            print(t.pivot(index="operator", columns="days_before", values="avg_miss").join(
                t[t.days_before == 1].set_index("operator").avg_miss_simple.rename("simple")).join(
                t.pivot(index="operator", columns="days_before", values="share_of_month_public").add_prefix("share_")).to_string())

    # ------------------------------------------------ quarterly read: two reported months plus a forecast of the third
    P = pd.read_csv(HERE / "panel.csv", parse_dates=["period_end"]).set_index(["operator", "period_end"]).passengers
    qr = []
    for which, fser in (("named", pd.concat([F[named[c]][comp == c] for c in OPS]).sort_index()), ("challenger", F[SEAS])):
        q = pd.DataFrame({"operator": comp, "pe": m.period_end, "actual": actual, "simple": naive, "fc": fser, "vis": vis, "hold": in_hold, "nc": nc})
        q = q[q.pe.dt.month.isin([3, 6, 9, 12]) & q.fc.notna() & q.vis]
        for r in q.itertuples():
            ms = [r.pe - pd.offsets.MonthEnd(i) for i in (2, 1, 0)]
            ly = [x - pd.offsets.MonthEnd(12) for x in ms]
            try:
                two, base = P[(r.operator, ms[0])] + P[(r.operator, ms[1])], sum(P[(r.operator, x)] for x in ly)
            except KeyError:
                continue
            ly3 = P[(r.operator, ly[2])]
            g = lambda x: ((two + ly3 * (1 + x / 100)) / base - 1) * 100  # noqa: E731
            qr.append({"which": which, "operator": r.operator, "quarter_end": r.pe.date(), "hold": r.hold, "nc": r.nc, "actual": g(r.actual), "fc": g(r.fc), "simple": g(r.simple)})
    Q = pd.DataFrame(qr)
    Q["win"] = (Q.fc - Q.actual).abs() < (Q.simple - Q.actual).abs()
    Q["miss"], Q["miss_simple"] = (Q.fc - Q.actual).abs(), (Q.simple - Q.actual).abs()
    print("\n=== Quarterly read (the quarter one day before its third month is reported: two reported months plus the forecast), outside 2020-23 ===")
    print(Q[Q.nc].groupby(["which", "operator"]).agg(quarters=("win", "size"), wins=("win", "sum"), miss=("miss", "mean"), miss_simple=("miss_simple", "mean")).round(2).to_string())
    if dh.SHOW_HOLDOUT:
        print("-- holdout quarters only")
        print(Q[Q.hold].groupby(["which", "operator"]).agg(quarters=("win", "size"), wins=("win", "sum"), miss=("miss", "mean"), miss_simple=("miss_simple", "mean")).round(2).to_string())
    Q.round(3).to_csv(HERE / "quarterly.csv", index=False)
    fo = pd.DataFrame({"operator": comp, "period_end": per, "actual": actual, "simple": naive, **F})
    fo[vis].round(2).to_csv(HERE / "forecasts.csv", index=False)


if __name__ == "__main__":
    main()
