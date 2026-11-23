"""Score the US airlines deep test.

    python -I analyse.py --no-holdout    choices made on quarters before the holdout; writes frozen_choices.json
    python -I analyse.py                 the single run that scores the holdout (needs frozen_choices.json)

The figure forecast is the quarter's reported flights, as growth on the same quarter a year earlier
(percent). A miss is the gap in points of growth. The holdout is quarters ending 2024-12-31 or later
(Q4 2024 to Q3 2026); with --no-holdout those rows are dropped straight after loading, so nothing
about them is computed or printed.

CANDIDATE FORECASTERS, WRITTEN DOWN BEFORE ANY SCORING (all no-fit; "count" = flown flights of the
airline in the BTS on-time file; "public months" = the months of the quarter whose file was posted
before the forecast date)

  By script (real lead: only files already posted the day before the release are used)
    A_part    reported a year ago x growth of the public months of this quarter on the same months a
              year ago. This is "count x the same period a year ago's ratio", part-period version.
              When no month of the quarter is public: growth of the latest three public months.
              DEFAULT NAMED FORECASTER (kind of business: a count of the same thing the company
              reports, seasonal, so the year-ago ratio; see the rule below).
    A_trend   A_part x the recent trend in the ratio (average of the last two reported quarters of
              reported growth / counted growth). The seasonal form that won at the airports.
    L_last    estimated full-quarter count x last quarter's ratio of reported to counted
              ("count x last period's ratio").
    S_avg4    estimated full-quarter count x the average ratio of the last four quarters.
    G_l3      reported a year ago x growth of the latest three public months, always.
  With a daily count the owner would collect (no lead by script; backtested with the BTS count as a
  stand-in for a tracker count)
    C_full        whole quarter: reported a year ago x count growth          (default collector form)
    C_full_trend  C_full x recent trend in the ratio
    C_full_last   whole-quarter count x last quarter's ratio
    C_m1, C_m12   first month only, first two months only
    C_day10, C_day20   first 10 and first 20 days of the quarter
  Fitted, information only: one ridge model across all companies on last quarter's growth, with and
  without A_part's growth.

SIMPLE FORECASTS, all scored on the same rows
    last (same as last quarter), lastgrowth (same growth as last quarter), yearago (same as a year
    ago), avg4 (average of the last four quarters), avg2y (average of the same quarter in the last
    two years). The hardest on each view is the one to beat; the one fixed before the holdout is
    also shown.

COMPANY GUIDANCE (information only, never an input of a named forecaster)
    guide_asm   Southwest only: reported a year ago x (1 + the midpoint of the seat-mile growth the
                company guided for the quarter in its previous results release), from guidance.csv
                (typed from the releases, one source per row). Seat miles are not trips, so this is
                a rough yardstick; it is scored on the quarters where a figure was given.

RULE THAT NAMES THE FORECASTER (run on pre-holdout rows only)
    The default is A_part (by script) and C_full (collector). Another no-fit form replaces the
    default for a company only if both have at least 12 scored pre-holdout quarters outside 2020 to
    2023 and its average miss is at least 5% smaller on both views (all pre-holdout quarters, and
    those outside 2020 to 2023).
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import deep_helpers as dh  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
HOLDOUT_START = "2024-12-31"
SHOW = dh.SHOW_HOLDOUT
SIMPLE = ["last", "lastgrowth", "yearago", "avg4", "avg2y"]
SCRIPT = ["A_part", "A_trend", "L_last", "S_avg4", "G_l3"]
COLLECT = ["C_full", "C_full_trend", "C_full_last", "C_m1", "C_m12", "C_day10", "C_day20"]
NAMES = {"LUV": "Southwest", "AAL": "American (mainline)", "SKYW": "SkyWest", "JBLU": "JetBlue",
         "ALK": "Alaska Air Group", "ULCC": "Frontier"}
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)


def load():
    f = pd.read_csv(HERE / "features.csv", dtype={"period_end": str})
    sc = pd.read_csv(HERE / "scope_changes.csv", dtype=str)
    excl = {(r.company, r.period_end) for r in sc.itertuples() if r.action == "exclude"}
    f["excluded"] = [(c, p) in excl for c, p in zip(f["company"], f["period_end"])]
    if not SHOW:
        f = f[f["period_end"] < HOLDOUT_START].copy()        # holdout rows leave memory here
    return f.reset_index(drop=True)


def growth(level, base):
    return 100 * (level / base - 1)


def forecasts(f, pt="final"):
    """Every forecaster as growth on the year-ago quarter, percent."""
    b = f["rep_l4"]
    o = pd.DataFrame(index=f.index)
    o["last"] = growth(f["rep_l1"], b)
    o["lastgrowth"] = growth(b * f["rep_l1"] / f["rep_l5"], b)
    o["yearago"] = 0.0 * b
    o["avg4"] = growth(f[["rep_l1", "rep_l2", "rep_l3", "rep_l4"]].mean(axis=1, skipna=False), b)
    o["avg2y"] = growth(f[["rep_l4", "rep_l8"]].mean(axis=1, skipna=False), b)
    g = f[f"g_part_{pt}"].where(f[f"k_{pt}"] > 0, f[f"g_l3_{pt}"])
    o["A_part"] = growth(b * g, b)
    o["A_trend"] = growth(b * g * f[f"trend2_{pt}"], b)
    est = f["cnt_full_ya"] * g
    o["L_last"] = growth(est * f[f"R_last_{pt}"], b)
    o["S_avg4"] = growth(est * f[f"R_avg4_{pt}"], b)
    o["G_l3"] = growth(b * f[f"g_l3_{pt}"], b)
    gc = f["cnt_full"] / f["cnt_full_ya"]
    o["C_full"] = growth(b * gc, b)
    o["C_full_trend"] = growth(b * gc * f["trend2_final"], b)
    o["C_full_last"] = growth(f["cnt_full"] * f["R_last_final"], b)
    for nm in ("m1", "m12", "day10", "day20"):
        o["C_" + nm] = growth(b * f["cnt_" + nm] / f["cnt_" + nm + "_ya"], b)
    o["C_qtd"] = growth(b * f[f"g_qtd_{pt}"], b)
    gp = HERE / "guidance.csv"
    o["guide_asm"] = np.nan
    if gp.exists():
        g = pd.read_csv(gp, dtype={"period_end": str})
        mid = {(r.company, r.period_end): (r.asm_growth_low + r.asm_growth_high) / 2 for r in g.itertuples()}
        o["guide_asm"] = [mid.get(k, np.nan) for k in zip(f["company"], f["period_end"])]
    return o


def views(f):
    p = f["period_end"]
    out = dh.not_covid(p)
    pre = p < HOLDOUT_START
    v = {"all": pd.Series(True, index=f.index), "outside 2020-23": out, "pre-holdout outside 2020-23": pre & out,
         "2020-23": ~out, "2024 on": p >= "2024-01-01"}
    if SHOW:
        v["holdout"] = ~pre
    return v


def score(fc, actual, simple, rows, fixed=None):
    """Score fc on rows where fc and all five simple forecasts exist; against the hardest simple
    forecast on those same rows, and against the fixed one."""
    r = rows & fc.notna() & actual.notna() & simple.notna().all(axis=1)
    n = int(r.sum())
    if n == 0:
        return None
    e = (fc[r] - actual[r]).abs()
    es = simple[r].sub(actual[r], axis=0).abs()
    hard = es.mean().idxmin()
    d = {"n": n, "miss": round(float(e.mean()), 2), "hardest": hard, "wins": int((e < es[hard]).sum()),
         "miss_hardest": round(float(es[hard].mean()), 2)}
    if fixed:
        d.update({"fixed": fixed, "wins_fixed": int((e < es[fixed]).sum()), "miss_fixed": round(float(es[fixed].mean()), 2)})
    return d


def table(f, o, y, fixed_by_co, names, vw):
    rows = []
    for co in list(NAMES) + ["POOL"]:
        cm = (f["company"] == co) if co != "POOL" else pd.Series(True, index=f.index)
        cm = cm & ~f["excluded"]
        for nm in names:
            for vn, vm in vw.items():
                s = score(o[nm], y, o[SIMPLE], cm & vm, fixed_by_co.get(co))
                if s:
                    rows.append({"company": co, "forecaster": nm, "view": vn, **s})
    return pd.DataFrame(rows)


def cell(t, co, nm, vn):
    x = t[(t["company"] == co) & (t["forecaster"] == nm) & (t["view"] == vn)]
    if x.empty:
        return ""
    x = x.iloc[0]
    return f"{x['wins']}/{x['n']} {x['miss']:.2f} v {x['miss_hardest']:.2f} ({x['hardest']})"


def choose(f, o, y):
    """Frozen choices from pre-holdout rows only."""
    pre = f["period_end"] < HOLDOUT_START
    out = dh.not_covid(f["period_end"])
    ch = {}
    for co in NAMES:
        cm = (f["company"] == co) & pre & ~f["excluded"]
        base = cm & o[SIMPLE].notna().all(axis=1) & o["A_part"].notna()
        rows = base & out if int((base & out).sum()) >= 3 else base
        miss = {s: float((o[s][rows] - y[rows]).abs().mean()) for s in SIMPLE}
        entry = {"hardest_simple": min(miss, key=miss.get) if rows.sum() else "lastgrowth",
                 "hardest_simple_chosen_on": "pre-holdout outside 2020-23" if int((base & out).sum()) >= 3 else "all pre-holdout",
                 "simple_misses": {k: round(v, 2) for k, v in miss.items()},
                 "pre_holdout_rows_outside_2020_23": int((base & out).sum())}
        for kind, default, cands in (("script", "A_part", SCRIPT), ("collector", "C_full", COLLECT)):
            named, why = default, "default by kind of business"
            for c in cands:
                if c == default:
                    continue
                both = cm & o[c].notna() & o[default].notna()
                if int((both & out).sum()) < 12:
                    continue
                m_all = [(o[k][both] - y[both]).abs().mean() for k in (c, default)]
                m_out = [(o[k][both & out] - y[both & out]).abs().mean() for k in (c, default)]
                if m_all[0] <= 0.95 * m_all[1] and m_out[0] <= 0.95 * m_out[1]:
                    named, why = c, "beat the default by 5% on both views over 12 or more quarters"
            entry[kind] = named
            entry[kind + "_why"] = why
        ch[co] = entry
    return ch


def sees_table(f):
    """First check: how steady is reported / counted? Outside 2020 to 2023, excluded quarters left out."""
    rows = []
    for co in NAMES:
        x = f[(f["company"] == co) & ~f["excluded"] & f["cnt_full"].notna()].copy()
        if x.empty:
            continue
        x["ratio"] = x["actual"] / x["cnt_full"]
        x["g_rep"] = growth(x["actual"], x["rep_l4"])
        x["g_cnt"] = growth(x["cnt_full"], x["cnt_full_ya"])
        x["gap"] = x["g_rep"] - x["g_cnt"]
        n = x[dh.not_covid(x["period_end"])]
        if n.empty:
            continue
        qtr = n.groupby(n["period_end"].str[5:7])["ratio"].mean()
        first, last = n.iloc[0], n.iloc[-1]
        rows.append({"company": co, "quarters": len(n),
                     "ratio_first": f"{first['ratio']:.3f} ({first['period_end'][:7]})",
                     "ratio_latest": f"{last['ratio']:.3f} ({last['period_end'][:7]})",
                     "ratio_min": round(n["ratio"].min(), 3), "ratio_max": round(n["ratio"].max(), 3),
                     "seasonal_swing_pct": round(100 * (qtr.max() / qtr.min() - 1), 2) if len(qtr) == 4 else np.nan,
                     "ratio_moves_yoy_pts": round(n["gap"].abs().mean(), 2),
                     "ratio_yoy_bias_pts": round(n["gap"].mean(), 2),
                     "reported_growth_abs_avg": round(n["g_rep"].abs().mean(), 2),
                     "reported_growth_sd": round(n["g_rep"].std(), 2),
                     "corr_growth": round(n["g_rep"].corr(n["g_cnt"]), 2) if len(n) > 3 else np.nan})
    t = pd.DataFrame(rows)
    t.to_csv(HERE / ("sees_summary.csv" if SHOW else "sees_summary_no_holdout.csv"), index=False)
    return t


def prev_year(pe):
    return str(int(pe[:4]) - 1) + pe[4:]


def live(ch, t):
    """Forecast of the next unreported quarter, as a range across the nearby versions. Runs only in
    the final run (it needs the latest reported quarters)."""
    rep_ = pd.read_csv(HERE / "reported.csv", dtype={"period_end": str})
    daily = pd.read_csv(HERE / "flights_daily.csv")
    daily["ym"] = daily["date"].str[:7]
    feat = pd.read_csv(HERE / "features.csv", dtype={"period_end": str})
    ends = {"03": "-03-31", "06": "-06-30", "09": "-09-30", "12": "-12-31"}
    out = []
    for co in NAMES:
        r = rep_[(rep_["company"] == co) & (rep_["backfilled"] == 0)].sort_values("period_end")
        val = dict(zip(r["period_end"], r["reported_value"]))
        last = r.iloc[-1]["period_end"]
        y, m = int(last[:4]), int(last[5:7])
        ny, nm = (y + 1, 3) if m == 12 else (y, m + 3)
        nxt = f"{ny}{ends['%02d' % nm]}"
        if prev_year(nxt) not in val or prev_year(last) not in val:
            continue
        b = float(val[prev_year(nxt)])
        mon = daily[daily["company"] == co].groupby("ym")["flown"].sum()
        l3 = list(mon.index[-3:])
        ya = [prev_year(k) for k in l3]
        g3 = mon[l3].sum() / mon[ya].sum()
        g1 = mon[l3[-1]] / mon[ya[-1]]
        ff = feat[(feat["company"] == co)].sort_values("period_end").tail(2)
        tr = float(np.mean((ff["actual"] / ff["rep_l4"]) / (ff["cnt_full"] / ff["cnt_full_ya"])))
        simple = {"yearago": b, "last": float(val[last]), "lastgrowth": b * float(val[last]) / float(val[prev_year(last)])}
        vers = {"latest three public months": b * g3, "latest public month": b * g1, "three months x ratio trend": b * g3 * tr}
        # no month of the next quarter is public yet, so the form in force is "latest three public months" (G_l3):
        # its own average miss outside 2020 to 2023 sets the width of the range
        x = t[(t["company"] == co) & (t["forecaster"] == "G_l3") & (t["view"] == "outside 2020-23")]
        miss = float(x["miss"].iloc[0]) if not x.empty else np.nan
        lo, hi = min(vers.values()) - b * miss / 100, max(vers.values()) + b * miss / 100
        out.append({"company": co, "quarter": nxt, "year_ago_reported": b, "months_used": l3[0] + " to " + l3[-1],
                    **{k: round(v) for k, v in vers.items()}, "range_low": round(lo), "range_high": round(hi),
                    "range_low_growth_pct": round(100 * (lo / b - 1), 1), "range_high_growth_pct": round(100 * (hi / b - 1), 1),
                    "typical_miss_points": miss, **{"simple_" + k: round(v) for k, v in simple.items()}})
    lv = pd.DataFrame(out)
    lv.to_csv(HERE / "live_forecast.csv", index=False)
    return lv


def signs(fc, y, rows, n=11):
    e = (fc - y)[rows & fc.notna()].tail(n)
    return "".join("+" if v > 0 else "-" for v in e)


def fitted(f, o, y):
    """Pooled ridge, walk-forward by quarter, with and without the flight data (information only)."""
    X = pd.DataFrame({"g_part": o["A_part"], "lastgrowth": o["lastgrowth"]})
    ok = ~f["excluded"] & X.notna().all(axis=1) & y.notna()
    periods = f["period_end"]
    tested = sorted(set(periods[ok]))
    mk = dh.linear_models()["ridge"]
    zero = pd.Series(0.0, index=f.index)
    res = {}
    for nm, cols in (("ridge_with_flights", ["g_part", "lastgrowth"]), ("ridge_without_flights", ["lastgrowth"])):
        res[nm] = dh.walk_forward(y.where(ok), X[cols].where(ok), zero, periods, tested, mk, min_train_periods=12)
    return pd.DataFrame(res)


def verdict(t, co, nm, lead_ok):
    def g(vn):
        x = t[(t["company"] == co) & (t["forecaster"] == nm) & (t["view"] == vn)]
        return None if x.empty else x.iloc[0]
    a, out, pre, ho = g("all"), g("outside 2020-23"), g("pre-holdout outside 2020-23"), g("holdout")
    if a is None or out is None:
        return "not testable", "no scored quarters"
    better = lambda x: x is not None and x["miss"] < x["miss_hardest"]      # noqa: E731
    wins70 = lambda x: x["wins"] >= 0.7 * x["n"]                             # noqa: E731
    few = out["n"] < 12
    if out["n"] < 6:
        return "not testable", f"{out['n']} usable quarters outside 2020-23"
    ahead = better(a) and better(out)
    ho_pass = ho is not None and ho["wins"] >= 5 and better(ho)
    if few:
        return ("promising but too few quarters to trust" if ahead and better(ho) else "skip"), \
            f"{out['n']} quarters outside 2020-23 (12 needed)"
    if ahead and wins70(a) and wins70(out) and ho_pass and lead_ok:
        if pre is not None and not better(pre):
            return "build with caution", "lost before the holdout outside 2020-23, won on it: the holdout counted twice"
        return "worth building", "all bars met (subject to independent review)"
    if ahead and better(ho):
        return "build with caution", "smaller average miss on every view but the win bars are not met"
    return "skip", "does not beat the hardest simple forecast on " + ", ".join(
        vn for vn, x in (("all", a), ("outside 2020-23", out), ("holdout", ho)) if x is not None and not better(x))


def main():
    f = load()
    y = growth(f["actual"], f["rep_l4"])
    o = forecasts(f)
    vw = views(f)
    if not SHOW:
        ch = choose(f, o, y)
        (HERE / "frozen_choices.json").write_text(json.dumps(ch, indent=1))
    else:
        if not (HERE / "frozen_choices.json").exists():
            sys.exit("run with --no-holdout first: frozen_choices.json is missing")
        ch = json.loads((HERE / "frozen_choices.json").read_text())
    dh.frozen_choices(target="reported flights, growth on the same quarter a year earlier (percent)",
                      holdout="quarters ending 2024-12-31 or later", **{
                          co: f"script={c['script']} ({c['script_why']}); collector={c['collector']}; "
                              f"hardest simple={c['hardest_simple']} ({c['hardest_simple_chosen_on']}, "
                              f"{c['pre_holdout_rows_outside_2020_23']} quarters outside 2020-23) {c['simple_misses']}"
                          for co, c in ch.items()})
    fixed = {co: c["hardest_simple"] for co, c in ch.items()}
    print("\nFirst check, does the count see the company (outside 2020-23; ratio = reported / counted):")
    print(sees_table(f).to_string(index=False))
    fit = fitted(f, o, y)
    o = pd.concat([o, fit], axis=1)
    allnames = SCRIPT + COLLECT + list(fit.columns) + ["guide_asm"] + SIMPLE
    t = table(f, o, y, fixed, allnames, vw)
    t.to_csv(HERE / ("summary.csv" if SHOW else "summary_no_holdout.csv"), index=False)

    print("\nRows per company (scored = all five simple forecasts and A_part exist, not excluded):")
    okr = ~f["excluded"] & o[SIMPLE].notna().all(axis=1) & o["A_part"].notna()
    print(pd.DataFrame({"rows": f.groupby("company").size(), "excluded": f.groupby("company")["excluded"].sum(),
                        "scored": okr.groupby(f["company"]).sum(),
                        "scored_outside_2020_23": (okr & dh.not_covid(f["period_end"])).groupby(f["company"]).sum()}).to_string())

    print("\nEach cell: wins/quarters, average miss v the hardest simple forecast's on the same rows (its name)")
    for co in list(NAMES) + ["POOL"]:
        print(f"\n--- {NAMES.get(co, 'All six companies pooled')} ({co})")
        tab = pd.DataFrame({vn: [cell(t, co, nm, vn) for nm in allnames] for vn in vw}, index=allnames)
        print(tab.to_string())

    # timeline: the script forecast and the collector forecast as they stood before the release
    tl = []
    for pt in ("d60", "d30", "d14", "d3", "final"):
        op = forecasts(f, pt)
        for co in NAMES:
            cm = (f["company"] == co) & ~f["excluded"] & dh.not_covid(f["period_end"])
            for nm in ("A_part", "C_qtd"):
                s = score(op[nm], y, o[SIMPLE], cm)
                if s:
                    tl.append({"company": co, "days_before_release": {"final": 1}.get(pt, int(pt[1:]) if pt != "final" else 1),
                               "forecaster": nm, **s,
                               "median_months_public": float(f.loc[cm, f"k_{pt}"].median()),
                               "median_days_counted": float(f.loc[cm, f"qtd_days_{pt}"].median())})
    tl = pd.DataFrame(tl)
    tl.to_csv(HERE / ("timeline.csv" if SHOW else "timeline_no_holdout.csv"), index=False)
    print("\nTimeline, outside 2020-23: average miss by days before the release")
    print(tl.pivot_table(index=["company", "forecaster"], columns="days_before_release", values="miss").to_string())
    print(tl.pivot_table(index=["company"], columns="days_before_release", values="miss_hardest").to_string())

    # by months public (the named script forecaster)
    print("\nA_part by number of the quarter's months public before the release (all views pooled, outside 2020-23):")
    for k in (0, 1, 2, 3):
        m = ~f["excluded"] & dh.not_covid(f["period_end"]) & (f["k_final"] == k)
        s = score(o["A_part"], y, o[SIMPLE], m)
        print("  months public", k, s)

    for co in NAMES:
        for k in (0, 1, 2):
            m = (f["company"] == co) & ~f["excluded"] & dh.not_covid(f["period_end"]) & (f["k_final"] == k)
            s_ = score(o[ch[co]["script"]], y, o[SIMPLE], m)
            if s_:
                print("  ", co, "months public", k, s_)

    # verdicts
    rows = []
    for co in NAMES:
        c = ch[co]
        cm = (f["company"] == co) & ~f["excluded"]
        sub = f[cm]
        lead = (pd.to_datetime(sub["release_date"]) - pd.to_datetime(
            sub["signal_date_final"].replace("", np.nan))).dt.days   # the named no-fit forms use no figure newer than a year old
        kshare = sub["k_final"].value_counts().sort_index().to_dict()
        for kind in ("script", "collector"):
            nm = c[kind]
            v, why = verdict(t, co, nm, True) if SHOW else ("(holdout not scored)", "")
            g = lambda vn, col: (t[(t.company == co) & (t.forecaster == nm) & (t.view == vn)][col].iloc[0]  # noqa: E731
                                 if not t[(t.company == co) & (t.forecaster == nm) & (t.view == vn)].empty else None)
            hang = ""
            if SHOW and g("outside 2020-23", "n"):
                hang = (f"outside 2020-23: {g('outside 2020-23', 'wins') - int(np.ceil(0.7 * g('outside 2020-23', 'n')))} "
                        f"wins above the 70% bar; holdout: {g('holdout', 'wins') - 5} above 5 of 8")
            ds = dh.score(o[nm], y, o[c["hardest_simple"]], cm & dh.not_covid(f["period_end"])) or {}
            gd = cm & o["guide_asm"].notna() & o[nm].notna() & dh.not_covid(f["period_end"])
            side = (np.sign(o[nm][gd] - o["guide_asm"][gd]) == np.sign(y[gd] - o["guide_asm"][gd]))
            rows.append({"company": co, "kind": kind, "named": nm, "verdict": v, "why": why,
                         "direction_vs_fixed_simple": ds.get("direction"), "big_moves": f"{ds.get('big_wins')}/{ds.get('big_n')}",
                         "right_side_of_guidance": f"{int(side.sum())}/{int(gd.sum())}" if gd.sum() else "",
                         **{vn: cell(t, co, nm, vn) for vn in vw},
                         "last_11_miss_signs": signs(o[nm], y, cm), "wins_margin": hang,
                         "months_public_counts": json.dumps({int(k): int(v2) for k, v2 in kshare.items()}),
                         "lead_days_script_median": float(lead.median()), "lead_days_script_min": float(lead.min()),
                         "lead_days_script_max": float(lead.max()),
                         "lead_days_collector_median": float((pd.to_datetime(sub["release_date"]) - pd.to_datetime(sub["period_end"])).dt.days.median() - 1)})
    vd = pd.DataFrame(rows)
    vd.to_csv(HERE / ("verdicts.csv" if SHOW else "verdicts_no_holdout.csv"), index=False)
    print("\nNamed forecasters:")
    print(vd.drop(columns=["why"]).T.to_string())
    if SHOW:
        print("\nVerdict reasons:")
        for r in vd.itertuples():
            print(f"  {r.company} {r.kind} {r.named}: {r.verdict} | {r.why}")
        fo = pd.concat([f[["company", "period_end", "release_date", "excluded", "k_final"]], y.rename("actual_growth"),
                        o.round(3)], axis=1)
        fo.to_csv(HERE / "forecasts.csv", index=False)
        ok_co = [r.company for r in vd.itertuples() if r.kind == "script" and r.verdict in ("worth building", "build with caution")]
        try:
            lv = live(ch, t)
        except Exception as e:  # noqa: BLE001  (the live forecast must not stop the scored run from being saved)
            lv = pd.DataFrame([{"error": repr(e)}])
        print("\nLIVE FORECASTS (forecasts, not results) of the next unreported quarter; companies at caution or better:", ok_co)
        print(lv.T.to_string())
        print("\nChance check: named script forecasters clearing 70% outside 2020-23 and 5 of 8 on the holdout:",
              int(((vd.kind == "script") & (vd.verdict == "worth building")).sum()), "of", len(NAMES))


if __name__ == "__main__":
    main()
