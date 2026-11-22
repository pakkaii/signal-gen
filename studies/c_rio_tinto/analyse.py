"""Deep test, Rio Tinto: do IMF PortWatch bulk-carrier counts at Dampier and Port Walcott forecast
the Pilbara iron ore shipments Rio Tinto reports each quarter?

Run:  .venv/Scripts/python -I studies/c_rio_tinto/analyse.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/c_rio_tinto/analyse.py                (scores the holdout once)

Reads reported.csv (make_reported.py) and data/ (get_data.py). Writes features.csv, sees_company.csv,
deep_summary.csv, timing.csv, forecasts.csv, weather_check.csv.

Fixed before any results (see deep_results.md):
  figure            quarterly Pilbara shipments, 100% basis, million tonnes; scored as year-on-year growth
                    (points) and as a miss in million tonnes
  signal            PortWatch dry-bulk export tonnes (and dry-bulk calls) at Dampier + Port Walcott, using only days
                    public LAG days before the forecast date, scaled to a full quarter by days
  simple forecasts  same as last quarter / same as a year ago / same growth as last quarter; the hardest before the holdout
  forecasters       solo (tonnes x last quarter's ratio); tonnes x four-quarter ratio; tonnes x year-ago ratio (which is
                    the same sum as "growth of the signal applied to last year's figure"); calls x four-quarter average
                    cargo per call; one ridge on the growth of tonnes and calls, for information
  naming            year-ago ratio if the ratio is seasonal (it moves less against a year ago than against last
                    quarter); else four-quarter ratio if it moves over 5% a quarter; else solo. A challenger must beat
                    that by 5% of the miss on both views and have as many quarters
  stop rule         if the ratio moves more per quarter than the figure's growth does, everything is for information
  holdout           last eight quarters, scored once
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh  # noqa: E402

pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
LAG = 11            # days from a day to its being public, worst case measured on 22 Nov 2026 (see timing.csv)
HORIZONS = (30, 14, 7, 1)
MIN_DAYS = 14       # no forecast from fewer than 14 public days of the quarter
SOLO, R4, RY, CALLS, RIDGE = ("solo: tonnes x last ratio", "tonnes x 4-quarter ratio", "tonnes x year-ago ratio (= signal growth)",
                              "calls x 4-quarter cargo per call", "ridge on growth of tonnes and calls (information)")
MARGIN = 0.05
QE = pd.offsets.QuarterEnd


def load_ports():
    out = {}
    for pid in ("port276", "port981", "port955"):
        x = pd.DataFrame(json.loads((HERE / "data" / "portwatch" / f"{pid}.json").read_text()))
        x["date"] = pd.to_datetime(x["date"])
        out[pid] = x.set_index("date").sort_index()
    return out


def build_features():
    rep = pd.read_csv(HERE / "reported.csv", parse_dates=["period_end", "release_date"]).set_index("period_end")
    P = load_ports()
    d, w = P["port276"], P["port981"]
    daily = pd.DataFrame({"t": (d.export_dry_bulk + w.export_dry_bulk) / 1e6, "c": d.portcalls_dry_bulk + w.portcalls_dry_bulk,
                          "t_dampier": d.export_dry_bulk / 1e6, "t_walcott": w.export_dry_bulk / 1e6,
                          "other_calls_dampier": d.portcalls - d.portcalls_dry_bulk, "zero_day": ((d.portcalls_dry_bulk + w.portcalls_dry_bulk) == 0)})
    newest = daily.index.max()
    full = daily.resample("QE").sum()
    full = full[full.index <= newest]                       # only complete quarters
    S = rep.reported_value
    rows = []
    for q in rep.index[rep.index >= "2019-03-31"]:
        qs = q - QE(1) + pd.Timedelta(days=1)
        nq = (q - qs).days + 1
        base = {"period_end": q, "release_date": rep.release_date[q], "reported": S[q], "year_ago": S.get(q - QE(4), np.nan),
                "last_q": S.get(q - QE(1), np.nan), "last_q_year_ago": S.get(q - QE(5), np.nan),
                "t_full": full.t.get(q, np.nan), "c_full": full.c.get(q, np.nan),
                "t_dampier_full": full.t_dampier.get(q, np.nan), "t_walcott_full": full.t_walcott.get(q, np.nan)}
        r_prev = [S.get(q - QE(k), np.nan) / full.t.get(q - QE(k), np.nan) for k in (1, 2, 3, 4)]
        k_prev = [S.get(q - QE(k), np.nan) / full.c.get(q - QE(k), np.nan) for k in (1, 2, 3, 4)]
        for h in HORIZONS:
            asof = rep.release_date[q] - pd.Timedelta(days=h)
            cut = min(asof - pd.Timedelta(days=LAG), q)
            part = daily[(daily.index >= qs) & (daily.index <= cut)]
            n = len(part)
            ok = n >= MIN_DAYS
            t_est = part.t.sum() * nq / n if ok else np.nan
            c_est = part.c.sum() * nq / n if ok else np.nan
            t_ya = full.t.get(q - QE(4), np.nan)
            c_ya = full.c.get(q - QE(4), np.nan)
            rows.append({**base, "h": h, "asof": asof, "data_through": cut, "days_public": n, "days_in_quarter": nq,
                         "t_est": t_est, "c_est": c_est,
                         "f_solo": t_est * r_prev[0], "f_r4": t_est * np.mean(r_prev), "f_ry": t_est * r_prev[3],
                         "f_calls": c_est * np.mean(k_prev),
                         "x_t_growth": 100 * (t_est / t_ya - 1), "x_c_growth": 100 * (c_est / c_ya - 1)})
    f = pd.DataFrame(rows)
    f["ratio_full"] = f.reported / f.t_full
    f["cargo_per_call_full"] = f.reported / f.c_full
    f["growth"] = 100 * (f.reported / f.year_ago - 1)
    f["last_growth"] = 100 * (f.last_q / f.last_q_year_ago - 1)
    f.round(4).to_csv(HERE / "features.csv", index=False)
    return f, daily, rep, P


def main():
    f, daily, rep, P = build_features()
    H = {h: g.sort_values("period_end").reset_index(drop=True) for h, g in f.groupby("h")}
    m = H[1]
    per = m.period_end.dt.strftime("%Y-%m-%d")
    actual, ya = m.growth, m.year_ago

    def g(level):                                           # a forecast in million tonnes -> year-on-year growth, %
        return 100 * (level / ya - 1)

    tested_rows = actual.notna() & m.f_solo.notna()
    test_all = sorted(per[tested_rows])
    pre, hold = dh.split_holdout(test_all)
    in_pre, in_hold = per.isin(pre), per.isin(hold)
    nc = dh.not_covid(per)
    lim = pd.Timestamp(hold[0]) if not dh.SHOW_HOLDOUT else pd.Timestamp("2999-01-01")
    print(f"Tested quarters {test_all[0]} to {test_all[-1]} ({len(test_all)}); holdout {hold[0]} to {hold[-1]}; "
          f"before the holdout {len(pre)}, of which outside 2020-23: {int((in_pre & nc).sum())}")

    # ------------------------------------------------ first check: does PortWatch see the company?
    v = m[m.period_end < lim].set_index("period_end")
    rows = []
    for label, sig in (("tonnes, both ports", v.t_full), ("calls, both ports", v.c_full), ("tonnes, Dampier only", v.t_dampier_full),
                       ("tonnes, Port Walcott only", v.t_walcott_full)):
        r = (v.reported / sig).dropna()
        lr = np.log(r)
        sg = 100 * (sig / sig.shift(4) - 1)
        ch = pd.DataFrame({"s": sg, "a": v.growth}).dropna()
        qq = pd.DataFrame({"s": np.log(sig).diff(), "a": np.log(v.reported).diff()}).dropna()
        rows.append({"signal": label, "quarters": len(r), "ratio_median": round(r.median(), 3), "ratio_first4": round(r.iloc[:4].mean(), 3),
                     "ratio_last4": round(r.iloc[-4:].mean(), 3),
                     "ratio_move_vs_last_quarter_pct": round(float(lr.diff().abs().median() * 100), 2),
                     "ratio_move_vs_year_ago_pct": round(float(lr.diff(4).abs().median() * 100), 2),
                     "ratio_move_vs_4q_average_pct": round(float((lr - np.log(r.rolling(4).mean().shift(1))).abs().median() * 100), 2),
                     "figure_typical_yoy_growth_pts": round(float(v.growth.abs().median()), 2),
                     "figure_typical_change_vs_last_quarter_pct": round(float(np.log(v.reported).diff().abs().median() * 100), 2),
                     "corr_yoy_growth": round(float(ch.s.corr(ch.a)), 2), "corr_change_in_growth": round(float(ch.s.diff().corr(ch.a.diff())), 2),
                     "corr_quarter_on_quarter_change": round(float(qq.s.corr(qq.a)), 2), "n_growth": len(ch)})
    sees = pd.DataFrame(rows)
    sees.to_csv(HERE / "sees_company.csv", index=False)
    print("\n=== Does PortWatch see Rio's shipments? (ratio = reported million tonnes / PortWatch figure, full quarters) ===")
    print(sees.T.to_string())
    print("\nQuarter by quarter (full quarters):")
    print(v[["reported", "t_full", "c_full", "ratio_full", "cargo_per_call_full", "growth"]].round(3).to_string())
    top = sees.iloc[0]
    seasonal = top.ratio_move_vs_year_ago_pct < top.ratio_move_vs_last_quarter_pct
    best_move = min(top.ratio_move_vs_last_quarter_pct, top.ratio_move_vs_year_ago_pct, top.ratio_move_vs_4q_average_pct)
    stop = best_move > top.figure_typical_yoy_growth_pts
    print(f"\nRatio movement {best_move}% (best of the three) against typical growth {top.figure_typical_yoy_growth_pts} points: "
          f"{'RATIO MOVES MORE THAN THE FIGURE - everything below is for information' if stop else 'the ratio is steadier than the figure moves'}")

    # ------------------------------------------------ simple forecasts and forecasters (all as growth, %)
    cands = {"same as a year ago": pd.Series(0.0, index=m.index), "same as last quarter": g(m.last_q), "same growth as last quarter": m.last_growth}
    nname, naive, miss_c = dh.harder_naive(actual, cands, in_pre & tested_rows)
    print("\nSimple forecasts before the holdout (average miss, points of growth):", {k: round(x, 2) for k, x in miss_c.items()}, "->", nname)
    F = {SOLO: g(m.f_solo), R4: g(m.f_r4), RY: g(m.f_ry), CALLS: g(m.f_calls)}
    X = m[["x_t_growth", "x_c_growth"]]
    F[RIDGE] = dh.walk_forward(actual, X, pd.Series(0.0, index=m.index), per, test_all if dh.SHOW_HOLDOUT else pre,
                               dh.linear_models()["ridge"], min_train_periods=12)
    F = {k: x.where(tested_rows) for k, x in F.items()}
    allm = (in_pre | in_hold) if dh.SHOW_HOLDOUT else in_pre
    eras = {"before holdout": in_pre, "before holdout, outside 2020-23": in_pre & nc, "2020-23": in_pre & ~nc}
    if dh.SHOW_HOLDOUT:
        eras.update({"holdout": in_hold, "all tested": allm, "outside 2020-23": allm & nc, "2024 on": allm & (per >= "2024")})
    simple = {"simple: " + nname: naive, **{"simple (other): " + k: x for k, x in cands.items() if k != nname}}
    Sm = dh.summarise({**simple, **F}, actual, naive, eras)
    lvl = {k: (x / 100 + 1) * ya for k, x in {**simple, **F}.items()}                       # back to million tonnes
    Sm["avg_miss_mt"] = [round(float((lvl[r.forecaster] - m.reported)[eras[r.era] & lvl[r.forecaster].notna() & naive.notna()].abs().mean()), 2)
                         for r in Sm.itertuples()]
    Vs = dh.summarise(F, actual, F[SOLO], eras)
    Sm = Sm.merge(Vs[["forecaster", "era", "wins"]].rename(columns={"wins": "wins_v_solo"}), on=["forecaster", "era"], how="left")
    Sm.drop(columns="group").to_csv(HERE / "deep_summary.csv", index=False)
    show = list(eras)
    print("\n=== Wins against the simple forecast / quarters, average miss (points of growth), direction ===")
    print(dh.wide(Sm, "ALL", show).to_string())
    print("\n=== Average miss in million tonnes ===")
    print(Sm.pivot(index="forecaster", columns="era", values="avg_miss_mt").reindex(index=list(dict.fromkeys(Sm.forecaster)), columns=show).to_string())
    print("\n=== Big-move quarters (top third by distance of the actual from the simple forecast): wins / quarters ===")
    print(Sm.assign(b=Sm.big_wins.astype(str) + "/" + Sm.big_n.astype(str)).pivot(index="forecaster", columns="era", values="b")
          .reindex(index=list(dict.fromkeys(Sm.forecaster)), columns=show).to_string())

    # ------------------------------------------------ naming, before the holdout
    def miss(name, mask):
        r = mask & F[name].notna() & actual.notna()
        return float((F[name] - actual)[r].abs().mean()) if r.sum() else np.nan

    default = RY if seasonal else (R4 if top.ratio_move_vs_last_quarter_pct > 5 else SOLO)
    b_all, b_ex = miss(default, in_pre), miss(default, in_pre & nc)
    n_d = int((in_pre & F[default].notna()).sum())
    named = default
    best = 2.0
    for k in (SOLO, R4, RY, CALLS):
        a, e, n_k = miss(k, in_pre), miss(k, in_pre & nc), int((in_pre & F[k].notna()).sum())
        good = k != default and n_k >= n_d and n_d >= 12 and a < b_all * (1 - MARGIN) and e < b_ex * (1 - MARGIN)
        print(f"  {k:48s} before holdout {a:5.2f} (n={n_k})  outside 2020-23 {e:5.2f}  {'beats the default by 5% on both' if good else ''}")
        if good and a / b_all + e / b_ex < best:
            named, best = k, a / b_all + e / b_ex
    dh.frozen_choices(target="year-on-year growth of quarterly Pilbara shipments (100% basis); miss also in million tonnes",
                      simple_forecast=nname, ratio_seasonal=bool(seasonal), default=default, named=named,
                      stop_rule="information only" if stop else "not triggered", lag_days=LAG,
                      holdout=f"{hold[0]} to {hold[-1]}", fitted_models="ridge, for information only")

    # ------------------------------------------------ timeline and lead
    col = {SOLO: "f_solo", R4: "f_r4", RY: "f_ry", CALLS: "f_calls"}
    tl = []
    for h in HORIZONS:
        hh = H[h]
        for name in dict.fromkeys((named, SOLO)):
            fc = (100 * (hh[col[name]] / hh.year_ago - 1)).where(tested_rows)
            for era, em in eras.items():
                s = dh.score(fc, actual, naive, em)
                if s:
                    tl.append({"forecaster": name, "days_before": h, "era": era, "n": s["n"], "wins": s["wins"], "avg_miss": s["avg_miss"],
                               "avg_miss_simple": s["avg_miss_simple"], "avg_miss_mt": round(float((hh[col[name]] - hh.reported)[em & fc.notna()].abs().mean()), 2),
                               "share_of_quarter_public": round(float((hh.days_public / hh.days_in_quarter)[em].mean()), 2)})
    T = pd.DataFrame(tl)
    print("\n=== Timeline: forecast by days before the release ===")
    print(T[T.era.isin(["before holdout", "holdout", "all tested"])].to_string(index=False))

    # timing.csv: the lag measured today, and when the full quarter was public against each release
    stamp = json.loads((HERE / "data" / "portwatch" / "stamp.json").read_text())
    newest, edit, today = pd.Timestamp(stamp["port276_newest_day"]), pd.Timestamp(stamp["service_last_edit_utc"][:10]), pd.Timestamp(stamp["downloaded_utc"][:10])
    print(f"\nPortWatch: newest day {newest.date()}, service last edited {edit.date()}, read {today.date()}: "
          f"{(edit - newest).days} days old when published, {(today - newest).days} days old today; next weekly refresh would make the worst case "
          f"{(edit - newest).days + 7} days")
    tm = m[["period_end", "release_date"]].copy()
    tm["days_quarter_end_to_release"] = (tm.release_date - tm.period_end).dt.days
    tm["full_quarter_public_worst_case"] = tm.period_end + pd.Timedelta(days=LAG)
    # weekly pattern seen today: published on a Tuesday, covering days up to the Friday before
    tm["full_quarter_public_weekly_pattern"] = [q + pd.Timedelta(days=4 + (1 - (q + pd.Timedelta(days=4)).weekday()) % 7) for q in tm.period_end]
    tm["lead_days_worst_case"] = (tm.release_date - tm.full_quarter_public_worst_case).dt.days
    tm["lead_days_weekly_pattern"] = (tm.release_date - tm.full_quarter_public_weekly_pattern).dt.days
    tm["portwatch_newest_day_today"], tm["portwatch_last_edit_today"], tm["read_on"] = newest.date(), edit.date(), today.date()
    tm.to_csv(HERE / "timing.csv", index=False)
    print("Days from quarter end to release: median", tm.days_quarter_end_to_release.median(), "range", tm.days_quarter_end_to_release.min(),
          tm.days_quarter_end_to_release.max(), "| lead once the full quarter is public: worst case median", tm.lead_days_worst_case.median(),
          "(min", tm.lead_days_worst_case.min(), "), weekly pattern median", tm.lead_days_weekly_pattern.median(), "(min", tm.lead_days_weekly_pattern.min(), ")")

    # ------------------------------------------------ weather check (another category): storms at the ports
    wx = []
    for name in ("dampier", "walcott"):
        j = json.loads((HERE / "data" / "weather" / f"{name}.json").read_text())["daily"]
        wx.append(pd.DataFrame(j).assign(time=lambda x: pd.to_datetime(x.time)).set_index("time").add_prefix(name + "_"))
    wx = pd.concat(wx, axis=1)
    gust = wx[["dampier_wind_gusts_10m_max", "walcott_wind_gusts_10m_max"]].max(axis=1)
    wq = pd.DataFrame({"storm_days_gust_over_75kmh": (gust >= 75).resample("QE").sum(), "max_gust_kmh": gust.resample("QE").max(),
                       "no_bulk_call_days": daily.zero_day.resample("QE").sum()})
    wc = m.set_index("period_end")[["reported", "growth", "t_full"]].join(wq)
    wc["quarter_on_quarter_pct"] = 100 * (wc.reported / wc.reported.shift(1) - 1)
    wc["named_forecast_miss_pts"] = (F[named] - actual).values
    wc = wc[wc.index < lim]
    wc.round(2).to_csv(HERE / "weather_check.csv")
    q1 = wc[wc.index.month == 3]
    print("\n=== Weather check, first quarters (cyclone season) ===")
    print(q1.round(1).to_string())
    print("All quarters: correlation of storm days with year-on-year growth", round(float(wc.storm_days_gust_over_75kmh.corr(wc.growth)), 2),
          "| of no-call days with growth", round(float(wc.no_bulk_call_days.corr(wc.growth)), 2),
          "| of storm days with the named forecast's miss", round(float(wc.storm_days_gust_over_75kmh.corr(wc.named_forecast_miss_pts)), 2))

    # ------------------------------------------------ peers, for information: Port Hedland and what else uses the two ports
    d, w, ph = P["port276"], P["port981"], P["port955"]
    yr = lambda s: s.resample("YE").sum()
    info = pd.DataFrame({"dampier_dry_bulk_export_mt": yr(d.export_dry_bulk) / 1e6, "walcott_dry_bulk_export_mt": yr(w.export_dry_bulk) / 1e6,
                         "dampier_tanker_calls": yr(d.portcalls_tanker), "dampier_dry_bulk_calls": yr(d.portcalls_dry_bulk),
                         "walcott_non_bulk_calls": yr(w.portcalls - w.portcalls_dry_bulk), "dampier_dry_bulk_import_mt": yr(d.import_dry_bulk) / 1e6,
                         "port_hedland_dry_bulk_export_mt": yr(ph.export_dry_bulk) / 1e6})
    info["rio_reported_mt"] = rep.reported_value.resample("YE").sum()
    print("\n=== By calendar year (2026 is part-year for the ports) ===")
    print(info[info.index < lim].round(1).to_string())

    fo = pd.DataFrame({"period_end": per, "release_date": m.release_date.dt.date, "actual_growth": actual, "actual_mt": m.reported,
                       "simple": naive, **F, **{k + " (Mt)": lvl[k] for k in F}})
    fo[allm].round(2).to_csv(HERE / "forecasts.csv", index=False)
    if dh.SHOW_HOLDOUT:
        print("\n=== Forecasts, quarter by quarter ===")
        print(fo[allm][["period_end", "actual_mt", "actual_growth", "simple", SOLO, R4, RY, CALLS]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
