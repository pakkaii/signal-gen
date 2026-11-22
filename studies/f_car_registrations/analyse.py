"""Deep test, car registrations: do free registration counts forecast the deliveries car makers report?

Run:  .venv/Scripts/python -I studies/f_car_registrations/analyse.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/f_car_registrations/analyse.py                (scores the holdout once)

Reads features.csv (see features.py). Figure: year-on-year growth of quarterly deliveries (%).
Nothing is fitted: every forecaster is a formula on counts public before the release.

Fixed before any results (see deep_results.md):
  simple forecasts  same growth as last quarter / same as a year ago; the harder one on quarters before the holdout
  forecasters       solo = Europe-wide registrations public at release, scaled to a quarter, x last quarter's ratio
                    the same with a four-quarter average ratio; Europe-wide growth with no ratio; Germany x last ratio;
                    Germany growth; blend (Europe-wide months, Germany for the month not yet out); Europe-wide growth
                    with months moved one earlier (short lag)
  views             all tested quarters; outside 2020-2023
  holdout           last eight calendar quarters, scored once. Named per company: solo; the four-quarter ratio instead
                    if the ratio moved more than 5% a quarter before the holdout; a challenger only if it beats that
                    by 5% of the miss on both views
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh  # noqa: E402

pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
NAMES = {"tesla": "Tesla (total deliveries)", "vw": "Volkswagen Group (Western Europe deliveries)", "polestar": "Polestar (retail sales)"}
TESTED = ["tesla", "vw"]
SOLO = "solo: Europe-wide x last ratio"
SMOOTH = "Europe-wide x 4-quarter ratio"
FC = {SOLO: "acea_f1", SMOOTH: "acea_f2", "Europe-wide growth, no ratio": "acea_growth", "Germany x last ratio": "kba_f1",
      "Germany growth, no ratio": "kba_growth", "blend: Europe-wide + Germany for the missing month": "blend_growth",
      "lag: Europe-wide, months moved one earlier": "acea_lag_growth"}
MARGIN = 0.05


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


def main():
    f = pd.read_csv(HERE / "features.csv", parse_dates=["period_end", "release_date", "asof", "acea_last_month_public", "kba_last_month_public"])
    H = {h: g.sort_values(["period_end", "company"]).reset_index(drop=True) for h, g in f.groupby("h")}
    m = H[1]
    per = m.period_end.dt.strftime("%Y-%m-%d")
    comp = m.company
    actual = m.growth
    zero = pd.Series(0.0, index=m.index)
    tested_rows = comp.isin(TESTED) & actual.notna() & (m.acea_f1.notna() | m.kba_f1.notna())
    test_all = sorted(per[tested_rows].unique())
    pre, hold = dh.split_holdout(test_all)
    in_pre, in_hold = per.isin(pre) & comp.isin(TESTED), per.isin(hold) & comp.isin(TESTED)
    nc = dh.not_covid(per)
    print(f"Tested quarters {test_all[0]} to {test_all[-1]} ({len(test_all)}); holdout {hold[0]} to {hold[-1]}")
    print("Rows per company with the solo forecast (before holdout / holdout):",
          {c: (int((in_pre & tested_rows & (comp == c)).sum()), int((in_hold & tested_rows & (comp == c)).sum())) for c in TESTED})

    # ------------------------------------------------ first check: do registrations see the company?
    lim = pd.Timestamp(hold[0]) if not dh.SHOW_HOLDOUT else pd.Timestamp("2999-01-01")
    rows = []
    for c in NAMES:
        g = m[(comp == c) & (m.period_end < lim)].set_index("period_end")
        for src, label in (("acea", "Europe-wide (ACEA)"), ("kba", "Germany (KBA)"), ("fin", "Finland (Traficom)")):
            if src + "_ratio" not in g or g[src + "_ratio"].notna().sum() < 3:
                continue
            r = g[src + "_ratio"].dropna()
            cover = 1 / r
            lr = np.log(r)
            step = pd.Series({q: lr[q] - lr[q - pd.offsets.QuarterEnd(1)] for q in lr.index if q - pd.offsets.QuarterEnd(1) in lr.index})
            # growth of registrations with the full quarter, known afterwards
            reg = g.value / g[src + "_ratio"]
            rg = pd.Series({q: reg[q] / reg[q - pd.offsets.QuarterEnd(4)] - 1 for q in reg.index if q - pd.offsets.QuarterEnd(4) in reg.index}) * 100
            dg = g.growth.reindex(rg.index)
            ok = rg.notna() & dg.notna()
            ch = pd.DataFrame({"r": rg[ok], "d": dg[ok]})
            dch = pd.DataFrame({q: ch.loc[q] - ch.loc[q - pd.offsets.QuarterEnd(1)] for q in ch.index if q - pd.offsets.QuarterEnd(1) in ch.index}).T
            rows.append({"company": c, "source": label, "quarters": len(r), "share_covered_median_pct": round(cover.median() * 100, 1),
                         "share_first_pct": round(cover.iloc[0] * 100, 1), "share_last_pct": round(cover.iloc[-1] * 100, 1),
                         "ratio_move_per_quarter_pct": round(float(step.abs().median() * 100), 1) if len(step) else np.nan,
                         "typical_growth_size_pts": round(float(g.growth.abs().median()), 1),
                         "typical_change_in_growth_pts": round(float(g.growth.diff().abs().median()), 1),
                         "n_growth": int(ok.sum()), "corr_yoy_growth": round(float(ch.r.corr(ch.d)), 2) if ok.sum() > 3 else np.nan,
                         "corr_change_in_growth": round(float(dch.r.corr(dch.d)), 2) if len(dch) > 3 else np.nan})
    sees = pd.DataFrame(rows)
    sees.to_csv(HERE / "sees_company.csv", index=False)
    print("\n=== Do registrations see the company? (share = registrations / reported figure, full quarters) ===")
    print(sees.to_string(index=False))

    # ------------------------------------------------ simple forecasts and forecasters
    base_rows = in_pre & tested_rows & m.last_growth.notna()
    naive, other, nname = pd.Series(np.nan, index=m.index), pd.Series(np.nan, index=m.index), {}
    for c in TESTED:                                     # the harder simple forecast is chosen per company
        cm = comp == c
        nm, _, miss_c = dh.harder_naive(actual, {"same growth as last quarter": m.last_growth, "same as a year ago": zero}, base_rows & cm)
        nname[c] = nm
        naive[cm] = (m.last_growth if nm.startswith("same growth") else zero)[cm]
        other[cm] = (zero if nm.startswith("same growth") else m.last_growth)[cm]
        print(f"Simple forecasts before the holdout, {c} (average miss, points):", {k: round(v, 1) for k, v in miss_c.items()}, "->", nm)
    F = {k: m[v].where(tested_rows) for k, v in FC.items() if v in m}
    allm = (in_pre | in_hold) if dh.SHOW_HOLDOUT else in_pre
    eras = {"all tested": allm, "before holdout": in_pre, "outside 2020-23": allm & nc, "outside 2020-23 before holdout": in_pre & nc,
            "2020-23": allm & ~nc}
    if dh.SHOW_HOLDOUT:
        eras["holdout"] = in_hold
    simple = {"simple: the harder one for each company": naive, "simple (the other one)": other}
    S = dh.summarise({**simple, **F}, actual, naive, eras, comp)
    V = dh.summarise(F, actual, F[SOLO], eras, comp)
    S = S.merge(V[["forecaster", "era", "group", "wins", "avg_miss_simple"]].rename(columns={"wins": "wins_v_solo", "avg_miss_simple": "avg_miss_solo"}),
                on=["forecaster", "era", "group"], how="left")
    S.to_csv(HERE / "summary.csv", index=False)
    show = ["before holdout", "outside 2020-23 before holdout"] + (["holdout", "all tested", "outside 2020-23"] if dh.SHOW_HOLDOUT else [])
    for g in ["ALL"] + TESTED:
        print(f"\n=== {NAMES.get(g, 'Both companies')}: wins against the simple forecast / rows, average miss, direction ===")
        print(dh.wide(S, g, show).to_string())
    print("\n=== Against the solo forecast: wins / rows, average miss ===")
    print(dh.wide(V, "ALL", show).to_string())

    # ------------------------------------------------ naming (before the holdout), per company
    def miss(name, mask):
        r = mask & F[name].notna() & actual.notna()
        return float((F[name] - actual)[r].abs().mean()) if r.sum() else np.nan

    named = {}
    for c in TESTED:
        cm = comp == c
        move = sees[(sees.company == c) & sees.source.str.startswith("Europe")].ratio_move_per_quarter_pct
        default = SMOOTH if len(move) and move.iloc[0] > 5 else SOLO
        b_all, b_ex = miss(default, in_pre & cm), miss(default, in_pre & nc & cm)
        best = (default, 2.0)
        for k in F:
            a, e = miss(k, in_pre & cm), miss(k, in_pre & nc & cm)
            n_k = int((in_pre & cm & F[k].notna() & actual.notna()).sum())
            n_d = int((in_pre & cm & F[default].notna() & actual.notna()).sum())
            good = k != default and n_k >= n_d and a < b_all * (1 - MARGIN) and (np.isnan(b_ex) or e < b_ex * (1 - MARGIN))
            print(f"  {c:6s} {k:52s} before holdout {a:6.2f} (n={n_k})  outside 2020-23 {e:6.2f}  {'beats the default by 5% on both' if good else ''}")
            if good and a / b_all + (1 if np.isnan(b_ex) else e / b_ex) < best[1]:
                best = (k, a / b_all + (1 if np.isnan(b_ex) else e / b_ex))
        n_pre = int((in_pre & cm & F[default].notna() & actual.notna()).sum())
        if n_pre < 12:                       # protocol: under 12 tested periods before the holdout, no challenger is named
            print(f"  ({c}: only {n_pre} quarters before the holdout, so the default is named; best challenger was {best[0]})")
            best = (default, 2.0)
        named[c] = best[0]
        print(f"  -> {c}: ratio moved {move.iloc[0] if len(move) else float('nan')}% a quarter; default {default}; named {best[0]}")
    dh.frozen_choices(target="year-on-year growth of quarterly deliveries", simple_forecast=nname, named=named,
                      rule="solo; 4-quarter ratio if the ratio moved over 5% a quarter; a challenger must beat it by 5% on both views and needs 12 quarters before the holdout",
                      holdout=f"{hold[0]} to {hold[-1]}", fitted_models="none (all forecasters are formulas)")

    # ------------------------------------------------ verdicts
    rows = []
    blank = {"n": 0, "wins": 0, "avg_miss": np.nan, "avg_miss_simple": np.nan, "direction": np.nan, "big_n": 0, "big_wins": 0}
    for c in TESTED:
        cm = comp == c
        for tag, name in (("named", named[c]), ("solo", SOLO)):
            a = dh.score(F[name], actual, naive, allm & cm) or blank
            e = dh.score(F[name], actual, naive, allm & nc & cm) or blank
            hh = (dh.score(F[name], actual, naive, in_hold & cm) if dh.SHOW_HOLDOUT else None) or blank
            ho = (dh.score(F[name], actual, other, in_hold & cm) if dh.SHOW_HOLDOUT else None) or blank
            sa = dh.score(F[name], actual, F[SOLO], allm & cm) or blank
            sh = (dh.score(F[name], actual, F[SOLO], in_hold & cm) if dh.SHOW_HOLDOUT else None) or blank
            rows.append({"company": c, "which": tag, "forecaster": name, "tested": a["n"], "wins": a["wins"], "miss": a["avg_miss"],
                         "miss_simple": a["avg_miss_simple"], "direction": a["direction"], "big_n": a["big_n"], "big_wins": a["big_wins"],
                         "ex_n": e["n"], "ex_wins": e["wins"], "ex_miss": e["avg_miss"], "ex_miss_simple": e["avg_miss_simple"],
                         "hold_n": hh["n"], "hold_wins": hh["wins"], "hold_miss": hh["avg_miss"], "hold_miss_simple": hh["avg_miss_simple"],
                         "hold_direction": hh["direction"], "hold_wins_v_other_simple": ho["wins"], "hold_miss_other_simple": ho["avg_miss_simple"],
                         "wins_v_solo": sa["wins"], "miss_solo": sa["avg_miss_simple"], "hold_wins_v_solo": sh["wins"], "hold_miss_solo": sh["avg_miss_simple"],
                         "verdict": verdict(a["n"], a["wins"], a["avg_miss"], a["avg_miss_simple"], e["n"], e["wins"], e["avg_miss"], e["avg_miss_simple"],
                                            hh["n"], hh["wins"], hh["avg_miss"], hh["avg_miss_simple"])})
    Vd = pd.DataFrame(rows)
    Vd.to_csv(HERE / "verdicts.csv", index=False)
    print("\n=== Named forecasters and solo ===")
    print(Vd.drop(columns="forecaster").to_string(index=False))
    from scipy.stats import binom
    nr = [r for r in rows if r["which"] == "named" and r["tested"] >= 12]
    ch = sum((1 - binom.cdf(int(np.ceil(0.7 * r["tested"])) - 1, r["tested"], 0.5)) * (1 - binom.cdf(4, max(r["hold_n"], 1), 0.5)) for r in nr)
    print(f"Companies expected to clear the win-count bars by chance: {ch:.2f} of {len(nr)}")

    # ------------------------------------------------ timeline and lead
    tl = []
    for h in sorted(H, reverse=True):
        for c in TESTED:
            cm = comp == c
            fc = H[h][FC[named[c]]].where(tested_rows)
            for era, em in {"before holdout": in_pre, **({"holdout": in_hold, "all tested": allm} if dh.SHOW_HOLDOUT else {})}.items():
                s = dh.score(fc, actual, naive, em & cm)
                if s:
                    tl.append({"company": c, "days_before": h, "era": era, "n": s["n"], "wins": s["wins"], "avg_miss": s["avg_miss"],
                               "avg_miss_simple": s["avg_miss_simple"], "europe_months_public": round(float(H[h].acea_months[em & cm].mean()), 2),
                               "germany_months_public": round(float(H[h].kba_months[em & cm].mean()), 2)})
    T = pd.DataFrame(tl)
    T.to_csv(HERE / "timeline.csv", index=False)
    print("\n=== Timeline: named forecast by days before the release ===")
    print(T.to_string(index=False))
    for c in list(TESTED) + ["polestar"]:
        cm = (comp == c) & ~m.release_estimated
        print(f"{c}: days from the last public Europe-wide month to the release: median "
              f"{(m.release_date - m.acea_last_month_public)[cm].dt.days.median()}, Germany: {(m.release_date - m.kba_last_month_public)[cm].dt.days.median()}; "
              f"months public at release: Europe {m.acea_months[cm & m.acea_f1.notna()].median()}, Germany {m.kba_months[cm & (m.kba_months > 0)].median()}")
    fo = pd.DataFrame({"company": comp, "period_end": per, "actual": actual, "simple": naive, **F})
    fo[(in_pre | in_hold) if dh.SHOW_HOLDOUT else in_pre].round(2).to_csv(HERE / "forecasts.csv", index=False)


if __name__ == "__main__":
    main()
