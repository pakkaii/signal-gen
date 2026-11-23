"""European airlines deep test: do Eurocontrol's daily flight counts forecast what airlines report?

Run twice:
    .venv/Scripts/python -I studies/f_airlines/analyse.py --no-holdout    (chooses and freezes; holdout rows are dropped on load)
    .venv/Scripts/python -I studies/f_airlines/analyse.py                 (scores the holdout once, with the frozen choices)

A "series" is one company, one reported figure and one flight-count signal:
    operator  flights of the airline's own group(s) from Eurocontrol's daily operator file (history from October 2023)
    airports  all flights at a fixed set of the airline's main airports (history from 2016): a stand-in, every airline included

Every forecaster is a formula with nothing estimated ("no-fit"). A = reported figure, S = flight count,
L = periods in a year (12 or 4):
    plain         S x last period's A/S
    growth_alone  A a year ago x growth of S on a year ago  (= S x the ratio of the same period a year ago)
    seasonal      growth_alone x (1 + drift), drift = average over the last K reported periods (K = 3 months or
                  2 quarters) of that period's own "growth of A divided by growth of S, minus 1"; periods for which
                  it cannot be computed are left out, and drift is zero if none can
    y2019         A in the same month of 2019 x S now / S then x last month's value of (A/A2019)/(S/S2019); monthly only
    smooth        S x average A/S of the last L periods
    *_p1, *_p2    growth_alone and seasonal using only the first 10 / 20 days of the month (monthly) or the first
                  month / first two months of the quarter (quarterly)
Simple forecasts: last (same as last period), same_growth (same growth as last period), year_ago, avg4 (average of
the last four periods), avg2y (average of the same period in the last two years).
A lagged reported figure is used only if it had been released by the forecast date (the day after the period ends).
Miss = absolute error as a percentage of the reported figure. Win = closer than the hardest simple forecast.
"""
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SHOW = dh.SHOW_HOLDOUT
HOLD = {"M": 12, "Q": 8}
PER_YEAR = {"M": 12, "Q": 4}
K_DRIFT = {"M": 3, "Q": 2}
COVID = (2020, 2021, 2022, 2023)
NAIVES = ["last", "same_growth", "year_ago", "avg4", "avg2y"]
FULL = ["seasonal", "growth_alone", "plain", "y2019", "smooth"]
PARTS = ["growth_alone_p1", "growth_alone_p2", "seasonal_p1", "seasonal_p2"]
DEFAULT = "seasonal"            # protocol: seasonal ratio -> same period a year ago with its recent trend
MARGIN = 0.95                   # a challenger must have at most 95% of the default's miss, and no fewer wins
FROZEN = HERE / "frozen_choices.json"
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)


def load():
    p = pd.read_csv(HERE / "panel.csv", dtype={"period": str})
    out = {}
    for (c, fig, sig), g in p.groupby(["company", "figure", "signal"]):
        freq = g["freq"].iloc[0]
        g = g.copy()
        g.index = pd.PeriodIndex(g["period"], freq=freq)
        g = g.sort_index()
        g["actual"] = g["reported_value"]
        g["period_end_ts"] = pd.to_datetime(g["period_end"])
        rel = pd.to_datetime(g["release_date"])
        g["release_ts"] = rel.fillna(g["period_end_ts"] + pd.Timedelta(days=60))     # undated comparatives: assume day 60
        hold = list(g.index[g["actual"].notna()][-HOLD[freq]:])
        g["holdout"] = g.index.isin(hold)
        if not SHOW:
            g = g[g.index < hold[0]]                # holdout rows never enter the no-holdout run
        out[(c, fig, sig)] = (g, freq, hold[0])
    return out


def lag_known(g, col, k, asof):
    """Value of column `col` k periods back, only if that period's figure had been released by `asof` (a Series of
    dates on g's index)."""
    v = g[col].reindex(g.index - k)
    r = g["release_ts"].reindex(g.index - k)
    v.index = g.index
    r.index = g.index
    return v.where(r <= asof)


def forecasts(g, freq):
    L, K = PER_YEAR[freq], K_DRIFT[freq]
    asof = g["period_end_ts"] + pd.Timedelta(days=1)
    A = lambda k: lag_known(g, "actual", k, asof)  # noqa: E731
    S = g["sig"]
    f = pd.DataFrame(index=g.index)
    g = g.copy()
    g["ratio"] = g["actual"] / g["sig"]
    growth = S / g["sig_ya"]
    ya = A(L)
    # realised drift of each past period: growth of A over growth of S, minus 1 (needs that period's year-ago figure)
    a_ya_any = g["actual"].reindex(g.index - L)
    a_ya_any.index = g.index
    g["drift_real"] = (g["actual"] / a_ya_any) / growth - 1
    d = pd.concat([lag_known(g, "drift_real", k, asof) for k in range(1, K + 1)], axis=1)
    drift = d.mean(axis=1, skipna=True).fillna(0.0)
    f["plain"] = S * lag_known(g, "ratio", 1, asof)
    f["growth_alone"] = ya * growth
    f["seasonal"] = f["growth_alone"] * (1 + drift)
    f["smooth"] = S * pd.concat([lag_known(g, "ratio", k, asof) for k in range(1, L + 1)], axis=1).mean(axis=1, skipna=False)
    if freq == "M":
        a19 = pd.Series([g["actual"].get(pd.Period(year=2019, month=p.month, freq="M"), np.nan) for p in g.index], index=g.index)
        g["rel19"] = (g["actual"] / a19) / (S / g["sig_2019"])
        f["y2019"] = (a19 * S / g["sig_2019"] * lag_known(g, "rel19", 1, asof)).where(g.index.year > 2019)
    else:
        f["y2019"] = np.nan
    for tag in ("p1", "p2"):
        gp = g[tag] / g[tag + "_ya"]
        f["growth_alone_" + tag] = ya * gp
        f["seasonal_" + tag] = ya * gp * (1 + drift)
    n = pd.DataFrame(index=g.index)
    n["last"] = A(1)
    n["same_growth"] = A(L) * A(1) / A(L + 1)
    n["year_ago"] = A(L)
    n["avg4"] = pd.concat([A(k) for k in range(1, 5)], axis=1).mean(axis=1, skipna=False)
    n["avg2y"] = (A(L) + A(2 * L)) / 2
    return f, n, drift


def views(g, first_hold):
    yr = pd.Series(g.index.year, index=g.index)
    ex = ~yr.isin(COVID)
    pre = pd.Series(g.index < first_hold, index=g.index)
    return {"all": pd.Series(True, index=g.index), "outside 2020-23": ex, "before holdout, outside 2020-23": ex & pre,
            "2024 on": yr >= 2024, "holdout": ~pre}


def pct_err(f, a):
    return (f / a - 1) * 100


def score(f, naive, a, rows):
    r = rows & f.notna() & naive.notna() & a.notna()
    n = int(r.sum())
    if n == 0:
        return None
    ef, en = pct_err(f, a)[r].abs(), pct_err(naive, a)[r].abs()
    s = dh.score(f / a * 100, a / a * 100, naive / a * 100, r)
    return {"n": n, "wins": int((ef < en).sum()), "miss": round(float(ef.mean()), 2), "miss_simple": round(float(en.mean()), 2),
            "direction": s["direction"], "big_n": s["big_n"], "big_wins": s["big_wins"]}


def sees_company(g, freq, label):
    """Is the ratio of the figure to the flight count steady? (rows on screen only: holdout rows are absent in a
    --no-holdout run)"""
    L = PER_YEAR[freq]
    x = g[g["actual"].notna() & g["sig"].notna()].copy()
    if len(x) < 3:
        return None
    x["ratio"] = x["actual"] / x["sig"]
    ex = x[~x.index.year.isin(COVID)]
    r1 = (ex["ratio"] / ex["ratio"].reindex(ex.index - 1).values - 1).abs() * 100
    ryo = (ex["ratio"] / ex["ratio"].reindex(ex.index - L).values - 1) * 100
    ag = (ex["actual"] / ex["actual"].reindex(ex.index - L).values - 1) * 100
    sg = (ex["sig"] / ex["sig_ya"] - 1) * 100
    dag = ag - ag.reindex(ag.index - 1).values
    dry = ryo - ryo.reindex(ryo.index - 1).values
    sub = ex.index.month if freq == "M" else ex.index.quarter
    seas = ex["ratio"].groupby(sub).mean()
    both = pd.concat([ag, sg], axis=1).dropna()
    dboth = pd.concat([dag, sg - sg.reindex(sg.index - 1).values], axis=1).dropna()
    return {"series": label, "periods": len(ex), "first": str(ex.index.min()), "last": str(ex.index.max()),
            "ratio_first_year": round(float(ex["ratio"][ex.index.year == ex.index.year.min()].mean()), 4),
            "ratio_last_year": round(float(ex["ratio"][ex.index.year == ex.index.year.max()].mean()), 4),
            "seasonal_swing_pct": round(float(seas.max() / seas.min() - 1) * 100, 1) if len(seas) >= L else np.nan,
            "ratio_moves_period_to_period_pct": round(float(r1.mean()), 2),
            "ratio_v_year_ago_avg_pct": round(float(ryo.mean()), 2), "ratio_v_year_ago_spread_pct": round(float(ryo.std()), 2),
            "ratio_trend_changes_per_period_pts": round(float(dry.abs().mean()), 2),
            "figure_growth_avg_abs_pct": round(float(ag.abs().mean()), 2),
            "figure_growth_changes_per_period_pts": round(float(dag.abs().mean()), 2),
            "corr_growth": round(float(both.corr().iloc[0, 1]), 2) if len(both) > 3 else np.nan,
            "corr_changes": round(float(dboth.corr().iloc[0, 1]), 2) if len(dboth) > 3 else np.nan,
            "n_growth_pairs": len(both)}


def choose(label, f, n, a, vw):
    """Script rule on rows before the holdout and outside 2020 to 2023 only."""
    rows = vw["before holdout, outside 2020-23"] & f[DEFAULT].notna() & a.notna()
    cover = {k: int((rows & n[k].notna()).sum()) for k in NAIVES}
    nrows = int(rows.sum())
    ok = [k for k in NAIVES if nrows and cover[k] >= 0.8 * nrows]
    if nrows < 4 or not ok:
        return {"named": DEFAULT, "hardest_simple": None, "rows_before_holdout_outside_2020_23": nrows,
                "why": "too few periods before the holdout: default form for a seasonal ratio; hardest simple forecast decided on the scored periods"}
    miss = {k: float(pct_err(n[k], a)[rows & n[k].notna()].abs().mean()) for k in ok}
    hard = min(miss, key=miss.get)
    tab = {}
    for name in FULL:
        s = score(f[name], n[hard], a, rows & f[name].notna())
        if s:
            tab[name] = s
    named, why = DEFAULT, "default form for a seasonal ratio"
    if tab[DEFAULT]["n"] >= 12:
        best = None
        for name, s in tab.items():
            if name == DEFAULT:
                continue
            same = rows & f[name].notna()
            sd, sc = score(f[DEFAULT], n[hard], a, same), score(f[name], n[hard], a, same)
            if sc["n"] >= 12 and sc["miss"] <= MARGIN * sd["miss"] and sc["wins"] >= sd["wins"]:
                if best is None or sc["miss"] < best[1]:
                    best = (name, sc["miss"], sd["miss"], sc["n"])
        if best:
            named, why = best[0], f"challenger beat the default on {best[3]} like-for-like periods before the holdout ({best[1]} v {best[2]})"
    else:
        why = "fewer than 12 scored periods before the holdout: default form kept"
    return {"named": named, "hardest_simple": hard, "simple_misses_before_holdout": {k: round(v, 2) for k, v in miss.items()},
            "rows_before_holdout_outside_2020_23": nrows, "why": why,
            "candidates_before_holdout": {k: f"{v['wins']}/{v['n']} {v['miss']} v {v['miss_simple']}" for k, v in tab.items()}}


def fitted(g, freq, vw):
    """Information only: least squares on growth, walk-forward, trained outside 2020 to 2023, with and without flights."""
    L = PER_YEAR[freq]
    asof = g["period_end_ts"] + pd.Timedelta(days=1)
    a1, aL, aL1 = (lag_known(g, "actual", k, asof) for k in (1, L, L + 1))
    y = (g["actual"] / aL - 1) * 100
    x_lag = (a1 / aL1 - 1) * 100
    x_fl = (g["sig"] / g["sig_ya"] - 1) * 100
    out = {}
    for name, X in (("fitted_without_flights", pd.concat([x_lag], axis=1)), ("fitted_with_flights", pd.concat([x_lag, x_fl], axis=1))):
        ok = y.notna() & X.notna().all(axis=1) & x_fl.notna()
        tr_ok = ok & vw["outside 2020-23"]
        pred = pd.Series(np.nan, index=g.index)
        for t in g.index[ok]:
            tr = tr_ok & (g.index < t)
            if tr.sum() < 24:
                continue
            Xm = np.column_stack([np.ones(int(tr.sum())), X[tr].values])
            beta = np.linalg.lstsq(Xm, y[tr].values, rcond=None)[0]
            pred[t] = beta[0] + X.loc[t].values @ beta[1:]
        out[name] = aL * (1 + pred / 100)
    return out


def timing():
    """Stage 0 table: when the flight count became public against each DATED release. No figures are used, only
    dates, so every release is listed in both runs. The operator file (and the daily airport file) shows each day
    the next morning; the monthly airport file appears about 16 days after month end (airports test, 22 releases)."""
    r = pd.read_csv(HERE / "reported.csv", dtype={"period": str})
    r = r[r["release_dated"].astype(str).str.lower().eq("true")]
    rows = []
    for (c, fig), g in r.groupby(["company", "figure"]):
        freq = g["freq"].iloc[0]
        for _, x in g.iterrows():
            per = pd.Period(x["period"], freq=freq)
            start, end = per.start_time.normalize(), per.end_time.normalize()
            rel = pd.Timestamp(x["release_date"])
            ndays = (end - start).days + 1
            rec = {"company": c, "figure": fig, "period": x["period"], "period_end": str(end.date()), "release_date": str(rel.date()),
                   "release_days_after_period_end": (rel - end).days,
                   "whole_period_public_days_before_release_daily_file": (rel - end).days - 1,
                   "whole_period_public_days_before_release_monthly_airport_file": (rel - end).days - 16}
            for k in (14, 7, 3, 1):     # share of the period's days public (next-morning file) k days before the release
                last_day_public = rel - pd.Timedelta(days=k + 1)
                rec[f"share_public_{k}d_before"] = round(float(np.clip(((last_day_public - start).days + 1) / ndays, 0, 1)), 2)
            rows.append(rec)
    t = pd.DataFrame(rows)
    t.to_csv(HERE / "timing.csv", index=False)
    g = t.groupby(["company", "figure"])
    out = g.agg(dated_releases=("period", "count"), release_day_min=("release_days_after_period_end", "min"),
                release_day_median=("release_days_after_period_end", "median"), release_day_max=("release_days_after_period_end", "max"),
                lead_daily_file_min=("whole_period_public_days_before_release_daily_file", "min"),
                lead_daily_file_median=("whole_period_public_days_before_release_daily_file", "median"),
                lead_monthly_airport_file_median=("whole_period_public_days_before_release_monthly_airport_file", "median"),
                share_14d=("share_public_14d_before", "mean"), share_7d=("share_public_7d_before", "mean"),
                share_3d=("share_public_3d_before", "mean"), share_1d=("share_public_1d_before", "mean")).round(2).reset_index()
    out.to_csv(HERE / "timing_summary.csv", index=False)
    print("\n=== Stage 0 timing: dated releases against the flight count (days; shares are of the period's days) ===")
    print(out.to_string(index=False))


def main():
    series = load()
    timing()
    frozen = {}
    if SHOW:
        if not FROZEN.exists():
            sys.exit("Run with --no-holdout first: frozen_choices.json is missing.")
        frozen = json.load(open(FROZEN))
    print("HOLDOUT SHOWN:", SHOW)
    summ, sees, choices, fc_rows, verd, timel = [], [], {}, [], [], []
    for (c, fig, sig), (g, freq, first_hold) in series.items():
        label = f"{c} | {fig} | {sig}"
        if g["sig"].notna().sum() == 0:
            continue
        f, n, drift = forecasts(g, freq)
        a = g["actual"]
        vw = views(g, first_hold)
        sc = sees_company(g, freq, label)
        if sc:
            sees.append(sc)
        if not SHOW:
            choices[label] = choose(label, f, n, a, vw)
            ch = choices[label]
        else:
            ch = frozen[label]
        named = ch["named"]
        hard = ch["hardest_simple"]
        if hard is None:        # too few periods before the holdout: the hardest on the scored periods decides (final run only)
            rows = f[named].notna() & a.notna()
            m = {k: float(pct_err(n[k], a)[rows & n[k].notna()].abs().mean()) for k in NAIVES if (rows & n[k].notna()).sum() >= 0.8 * max(1, rows.sum())}
            hard = min(m, key=m.get) if m else "year_ago"
            ch = dict(ch, hardest_simple_on_scored_periods=hard, simple_misses_on_scored_periods={k: round(v, 2) for k, v in m.items()})
        allf = {**{k: f[k] for k in FULL + PARTS}, **{"simple:" + k: n[k] for k in NAIVES}}
        if sig == "airports" and c == "Ryanair":
            allf.update(fitted(g, freq, vw))
        base_rows = f[named].notna() & a.notna() & n[hard].notna()
        for name, fs in allf.items():
            for vn, vm in vw.items():
                # like for like: every forecaster is scored on the named forecaster's rows where it exists itself
                s = score(fs, n[hard], a, vm & base_rows)
                if s:
                    summ.append({"series": label, "forecaster": name, "named": name == named, "view": vn, **s,
                                 "hardest_simple": hard})
        # hardest simple forecast on the holdout itself
        if SHOW:
            hr = vw["holdout"] & base_rows
            hm = {k: round(float(pct_err(n[k], a)[hr & n[k].notna()].abs().mean()), 2) for k in NAIVES if (hr & n[k].notna()).sum()}
            e = pct_err(f[named], a)[base_rows]
            last11 = e.dropna().iloc[-11:]
            ex, ho, al, pre = (score(f[named], n[hard], a, vw[v] & base_rows) for v in ("outside 2020-23", "holdout", "all", "before holdout, outside 2020-23"))
            y24 = score(f[named], n[hard], a, vw["2024 on"] & base_rows)
            hh = min(hm, key=hm.get) if hm else None
            ho_fair = score(f[named], n[hh], a, vw["holdout"] & base_rows & n[hh].notna()) if hh else None
            need_h = 8 if freq == "M" else 5
            rel = g[g["release_dated"].astype(str).str.lower().eq("true") & a.notna()]
            lead = (pd.to_datetime(rel["release_date"]) - rel["period_end_ts"]).dt.days - 1
            verd.append({"series": label, "named": named, "hardest_simple": hard,
                         "all": f"{al['wins']}/{al['n']} {al['miss']} v {al['miss_simple']}" if al else "",
                         "outside_2020_23": f"{ex['wins']}/{ex['n']} {ex['miss']} v {ex['miss_simple']}" if ex else "",
                         "before_holdout_outside_2020_23": f"{pre['wins']}/{pre['n']} {pre['miss']} v {pre['miss_simple']}" if pre else "none",
                         "since_2024": f"{y24['wins']}/{y24['n']} {y24['miss']} v {y24['miss_simple']}" if y24 else "",
                         "holdout": f"{ho['wins']}/{ho['n']} {ho['miss']} v {ho['miss_simple']}" if ho else "",
                         "hardest_simple_on_holdout": hh, "holdout_v_that": f"{ho_fair['wins']}/{ho_fair['n']} {ho_fair['miss']} v {ho_fair['miss_simple']}" if ho_fair else "",
                         "simple_misses_on_holdout": json.dumps(hm),
                         "last11_signs": f"{int((last11 > 0).sum())} over, {int((last11 < 0).sum())} under (avg {last11.mean():+.2f}%)",
                         "margin_70pct_outside": (ex["wins"] - math.ceil(0.7 * ex["n"])) if ex else None,
                         "margin_holdout": (ho["wins"] - need_h) if ho else None,
                         "direction_outside": ex["direction"] if ex else None,
                         "big_moves_outside": f"{ex['big_wins']}/{ex['big_n']}" if ex else "",
                         "lead_days_full_period_min_med_max": f"{lead.min()}/{int(lead.median())}/{lead.max()}" if len(lead) else "",
                         "n_dated_releases": len(lead)})
            for nm in FULL + PARTS + ["simple:" + k for k in NAIVES]:
                fs = allf[nm]
                for t in g.index[base_rows]:
                    fc_rows.append({"series": label, "period": str(t), "forecaster": nm, "forecast": fs.get(t), "actual": a[t],
                                    "pct_error": round(float(pct_err(fs, a).get(t)), 3) if pd.notna(fs.get(t)) else None,
                                    "holdout": bool(vw["holdout"][t])})
            # live forecast for the next unreported period
            live(c, fig, sig, freq, g, named, timel)
    S = pd.DataFrame(summ)
    tag = "" if SHOW else "_no_holdout"
    S.to_csv(HERE / f"summary{tag}.csv", index=False)
    pd.DataFrame(sees).to_csv(HERE / f"sees_company{tag}.csv", index=False)
    print("\n=== First check: is the figure-per-flight ratio steady? (outside 2020 to 2023) ===")
    print(pd.DataFrame(sees).to_string(index=False))
    if not SHOW:
        json.dump(choices, open(FROZEN, "w"), indent=1)
        dh.frozen_choices(**{k: f"{v['named']} | hardest simple: {v['hardest_simple']} | {v['why']}" for k, v in choices.items()})
        for k, v in choices.items():
            print(k, json.dumps(v))
    for label in dict.fromkeys(S["series"]):
        x = S[S["series"] == label]
        x = x.assign(cell=x["wins"].astype(str) + "/" + x["n"].astype(str) + " " + x["miss"].map("{:.2f}".format) + " v " + x["miss_simple"].map("{:.2f}".format))
        t = x.pivot(index="forecaster", columns="view", values="cell").reindex(columns=[v for v in ("all", "outside 2020-23", "before holdout, outside 2020-23", "2024 on", "holdout") if v in set(x["view"])])
        nm = x[x["named"]]["forecaster"].iloc[0] if x["named"].any() else "?"
        print(f"\n=== {label}   (named: {nm}; hardest simple: {x['hardest_simple'].iloc[0]})  wins/periods, miss v hardest simple's miss ===")
        print(t.fillna("").to_string())
    if SHOW:
        V = pd.DataFrame(verd)
        V.to_csv(HERE / "verdict_inputs.csv", index=False)
        print("\n=== Named forecasters (inputs to the verdicts) ===")
        print(V.T.to_string())
        pd.DataFrame(fc_rows).to_csv(HERE / "forecasts.csv", index=False)
        pd.DataFrame(timel).to_csv(HERE / "live_forecasts.csv", index=False)
        print("\n=== Live forecasts (forecasts, not reported figures) ===")
        print(pd.DataFrame(timel).to_string(index=False))


def live(c, fig, sig, freq, g, named, out):
    """Forecast of the next unreported period(s) from the newest signal, every nearby version."""
    s = pd.read_csv(HERE / "signal_by_company.csv", dtype={"period": str})
    s = s[(s.company == c) & (s.signal == sig) & (s.freq == freq)]
    if s.empty or fig.endswith("_month"):
        return
    s.index = pd.PeriodIndex(s["period"], freq=freq)
    last = g.index[g["actual"].notna()].max()
    L = PER_YEAR[freq]
    add = s[s.index > last]
    if freq == "M":      # the running month is in the monthly file only as its first 10 / 20 days
        om = pd.read_csv(HERE / "flights_operator_monthly.csv") if sig == "operator" else None
    for t in add.index[:2]:
        row = add.loc[t]
        g2 = pd.concat([g, pd.DataFrame({"sig": row["sig"], "sig_ya": row["sig_ya"], "sig_2019": row["sig_2019"], "p1": row["p1"],
                                         "p1_ya": row["p1_ya"], "p2": row["p2"], "p2_ya": row["p2_ya"], "actual": np.nan,
                                         "period_end_ts": t.end_time.normalize(), "release_ts": pd.NaT}, index=pd.PeriodIndex([t], freq=freq))])
        g2 = g2[~g2.index.duplicated(keep="last")].sort_index()
        f, n, drift = forecasts(g2, freq)
        rec = {"series": f"{c} | {fig} | {sig}", "period": str(t), "named": named, "year_ago_figure": g["actual"].get(t - L),
               "drift_used_pct": round(float(drift[t]) * 100, 2)}
        for k in FULL + PARTS:
            v = f[k].get(t)
            rec[k] = round(float(v), 3) if pd.notna(v) else None
        for k in NAIVES:
            v = n[k].get(t)
            rec["simple:" + k] = round(float(v), 3) if pd.notna(v) else None
        if sig == "operator" and pd.isna(row["sig"]):
            # period still running: growth of every day published so far against the same calendar days a year earlier
            days, gr = to_date_growth(c, t)
            if days:
                ya = g["actual"].get(t - L)
                rec["days_counted_so_far"] = days
                rec["flight_growth_so_far_pct"] = round((gr - 1) * 100, 2)
                rec["growth_alone_to_date"] = round(float(ya * gr), 3)
                rec["seasonal_to_date"] = round(float(ya * gr * (1 + drift[t])), 3)
        out.append(rec)


GROUPS = {"Ryanair": ["Ryanair Group"], "easyJet": ["easyJet Group"], "Wizz Air": ["Wizz Air Group"],
          "Lufthansa": ["Lufthansa Airlines", "SWISS Group", "Austrian Airlines", "Brussels Airlines", "Eurowings Group"]}
_DAILY = {}


def to_date_growth(company, period):
    """(days counted, flights so far / flights on the same calendar days a year earlier) for a running month or
    quarter, from today's operator file only (its current-year and previous-year columns)."""
    if "d" not in _DAILY:
        d = pd.read_csv(HERE / "flights_operator_daily.csv", parse_dates=["day"])
        _DAILY["d"] = d[d["vintage"] == "live"]
    d = _DAILY["d"]
    d = d[d["entity"].isin(GROUPS[company])]
    cur = d[d["kind"] == "cur"].groupby("day")["flights"].sum()
    prev = d[d["kind"] == "prev"].groupby("day")["flights"].sum()
    days = [x for x in pd.date_range(period.start_time.normalize(), period.end_time.normalize()) if x in cur.index]
    ya_days = [x - pd.DateOffset(years=1) for x in days]
    if not days or any(x not in prev.index for x in ya_days):
        return 0, np.nan
    return len(days), float(cur.reindex(days).sum() / prev.reindex(ya_days).sum())


if __name__ == "__main__":
    main()
