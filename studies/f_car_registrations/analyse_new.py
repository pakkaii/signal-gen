"""Car registrations, update: BMW Group (battery-electric deliveries), Renault Group (worldwide sales), Polestar.

Run:  .venv/Scripts/python -I studies/f_car_registrations/analyse_new.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/f_car_registrations/analyse_new.py                (scores the holdout once)

Separate from analyse.py so that nothing changes for Volkswagen and Tesla, whose holdouts are already scored.
Same rules as analyse.py: figure = year-on-year growth of the quarterly figure (%); nothing fitted; the harder simple
forecast chosen per company before the holdout; holdout = Q4 2024 to Q3 2026, scored once; named forecaster = the
no-fit solo, or the four-quarter ratio if the ratio moved more than 5% a quarter before the holdout; a challenger only
with 12 tested quarters before the holdout and a 5% better miss on both views.

Solo per company (registrations public one day before the release, scaled to a full quarter, x last quarter's ratio):
  renault   Europe-wide registrations of Renault Group cars (ACEA)
  bmw_bev   German registrations of battery-electric BMW and MINI cars (KBA); no Europe-wide count by maker and fuel exists
  polestar  German registrations (KBA): first check only, it covers under 15% of the figure
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import deep_helpers as dh  # noqa: E402
from analyse import verdict, MARGIN  # noqa: E402

pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
NAMES = {"bmw_bev": "BMW Group (battery-electric deliveries)", "renault": "Renault Group (worldwide sales)", "polestar": "Polestar (retail sales)"}
TESTED = ["bmw_bev", "renault"]
HOLD = ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]
FC = {"renault": {"solo: Europe-wide x last ratio": "acea_f1", "Europe-wide x 4-quarter ratio": "acea_f2",
                  "Europe-wide growth, no ratio": "acea_growth", "blend: Europe-wide + Germany for the missing month": "blend_growth",
                  "Germany x last ratio": "kba_f1", "Germany growth, no ratio": "kba_growth"},
      "bmw_bev": {"solo: Germany battery-electric x last ratio": "kba_f1", "Germany battery-electric x 4-quarter ratio": "kba_f2",
                  "Germany battery-electric growth, no ratio": "kba_growth"}}
MAIN = {"renault": "acea", "bmw_bev": "kba", "polestar": "kba"}


def main():
    f = pd.read_csv(HERE / "features.csv", parse_dates=["period_end", "release_date", "asof", "acea_last_month_public", "kba_last_month_public"])
    f = f[f.company.isin(NAMES)].replace([np.inf, -np.inf], np.nan)
    H = {h: g.sort_values(["company", "period_end"]).reset_index(drop=True) for h, g in f.groupby("h")}
    m = H[1]
    per, comp, actual = m.period_end.dt.strftime("%Y-%m-%d"), m.company, m.growth
    zero = pd.Series(0.0, index=m.index)
    in_hold = per.isin(HOLD)
    in_pre = ~in_hold
    nc = dh.not_covid(per)
    lim = pd.Timestamp(HOLD[0]) if not dh.SHOW_HOLDOUT else pd.Timestamp("2999-01-01")

    # ------------------------------------------------ first check: do registrations see the company?
    rows = []
    for c in NAMES:
        g = m[(comp == c) & (m.period_end < lim)].set_index("period_end")
        for src, label in (("acea", "Europe-wide (ACEA)"), ("kba", "Germany (KBA)")):
            if g[src + "_ratio"].notna().sum() < 3:
                continue
            r = g[src + "_ratio"].dropna()
            cover, lr = 1 / r, np.log(r)
            step = pd.Series({q: lr[q] - lr[q - pd.offsets.QuarterEnd(1)] for q in lr.index if q - pd.offsets.QuarterEnd(1) in lr.index})
            reg = g.value / g[src + "_ratio"]
            rg = pd.Series({q: reg[q] / reg[q - pd.offsets.QuarterEnd(4)] - 1 for q in reg.index if q - pd.offsets.QuarterEnd(4) in reg.index}) * 100
            dg = g.growth.reindex(rg.index)
            ok = rg.notna() & dg.notna()
            ch = pd.DataFrame({"r": rg[ok], "d": dg[ok]})
            dch = pd.DataFrame({q: ch.loc[q] - ch.loc[q - pd.offsets.QuarterEnd(1)] for q in ch.index if q - pd.offsets.QuarterEnd(1) in ch.index}).T
            rows.append({"company": c, "source": label, "quarters": len(r), "share_median_pct": round(cover.median() * 100, 1),
                         "share_min_pct": round(cover.min() * 100, 1), "share_first_pct": round(cover.iloc[0] * 100, 1),
                         "share_last_pct": round(cover.iloc[-1] * 100, 1),
                         "ratio_move_per_quarter_pct": round(float(step.abs().median() * 100), 1) if len(step) else np.nan,
                         "typical_change_in_growth_pts": round(float(g.growth.diff().abs().median()), 1),
                         "typical_growth_size_pts": round(float(g.growth.abs().median()), 1),
                         "n_growth": int(ok.sum()), "corr_growth": round(float(ch.r.corr(ch.d)), 2) if ok.sum() > 3 else np.nan,
                         "corr_change_in_growth": round(float(dch.r.corr(dch.d)), 2) if len(dch) > 3 else np.nan})
    sees = pd.DataFrame(rows)
    sees.to_csv(HERE / "sees_company_new.csv", index=False)
    print("=== Do registrations see the company? (share = registrations / reported figure, full quarters"
          + ("" if dh.SHOW_HOLDOUT else ", before the holdout") + ") ===")
    print(sees.to_string(index=False))

    # ------------------------------------------------ pattern inside the quarter (the Tesla lesson)
    reg = pd.read_csv(HERE / "registrations_monthly.csv", parse_dates=["month"])
    print("\n=== Share of a quarter's registrations that falls in its third month (an even quarter gives about 33-38%) ===")
    for src, s in (("acea", "renault"), ("kba", "renault"), ("kba", "bmw_bev"), ("kba", "polestar"), ("acea", "tesla"), ("acea", "vw")):
        x = reg[(reg.source == src) & (reg.series == s) & (reg.month >= "2021-01-01") & (reg.month < lim)].set_index("month").n
        q = x.groupby(x.index.to_period("Q"))
        sh = (q.last() / q.sum())[q.count() == 3] * 100
        print(f"  {src:5s} {s:9s} median {sh.median():5.1f}%   range {sh.min():5.1f} to {sh.max():5.1f}   ({len(sh)} quarters)")

    # ------------------------------------------------ forecasters
    S_all, V_rows, tl, fo = [], [], [], []
    chance = []
    for c in TESTED:
        cm = comp == c
        F = {k: m[v].where(cm) for k, v in FC[c].items()}
        names = list(F)
        solo, smooth = names[0], names[1]
        tested = cm & actual.notna() & F[solo].notna()
        F = {k: v.where(tested) for k, v in F.items()}
        pre, hold = in_pre & tested, in_hold & tested
        nm, _, miss_c = dh.harder_naive(actual, {"same growth as last quarter": m.last_growth, "same as a year ago": zero}, pre & m.last_growth.notna())
        naive = m.last_growth if nm.startswith("same growth") else zero
        other = zero if nm.startswith("same growth") else m.last_growth
        print(f"\n\n################ {NAMES[c]} ################")
        print(f"Tested quarters: {int(pre.sum())} before the holdout ({per[pre].min()} to {per[pre].max()}), {int(hold.sum())} in the holdout")
        print("Simple forecasts before the holdout (average miss, points):", {k: round(v, 1) for k, v in miss_c.items()}, "->", nm)
        allm = (pre | hold) if dh.SHOW_HOLDOUT else pre
        eras = {"before holdout": pre, "outside 2020-23 before holdout": pre & nc}
        if dh.SHOW_HOLDOUT:
            eras.update({"holdout": hold, "all tested": allm, "outside 2020-23": allm & nc, "2020-23": allm & ~nc})
        S = dh.summarise({"simple (the other one)": other.where(tested), **F}, actual, naive, eras)
        S.insert(0, "company", c)
        S_all.append(S)
        print(dh.wide(S, "ALL", list(eras)).to_string())

        def miss(name, mask):
            r = mask & F[name].notna() & actual.notna()
            return float((F[name] - actual)[r].abs().mean()) if r.sum() else np.nan

        move = sees[(sees.company == c) & sees.source.str.startswith("Europe" if MAIN[c] == "acea" else "Germany")].ratio_move_per_quarter_pct.iloc[0]
        default = smooth if move > 5 else solo
        b_all, b_ex = miss(default, pre), miss(default, pre & nc)
        best = (default, 2.0)
        for k in F:
            a, e = miss(k, pre), miss(k, pre & nc)
            good = k != default and a < b_all * (1 - MARGIN) and (np.isnan(b_ex) or e < b_ex * (1 - MARGIN))
            print(f"  {k:52s} before holdout {a:6.2f}  outside 2020-23 {e:6.2f}  {'beats the default by 5% on both' if good else ''}")
            if good and a / b_all + (1 if np.isnan(b_ex) else e / b_ex) < best[1]:
                best = (k, a / b_all + (1 if np.isnan(b_ex) else e / b_ex))
        n_pre = int(pre.sum())
        if n_pre < 12:
            print(f"  (only {n_pre} quarters before the holdout, so the default is named; best challenger was {best[0]})")
            best = (default, 2.0)
        named = best[0]
        dh.frozen_choices(company=NAMES[c], target="year-on-year growth of the quarterly figure", simple_forecast=nm,
                          ratio_move_per_quarter_pct=move, named=named,
                          rule="solo; 4-quarter ratio if the ratio moved over 5% a quarter; a challenger needs 12 quarters before the holdout and 5% on both views",
                          holdout=f"{HOLD[0]} to {HOLD[-1]}", fitted_models="none")

        blank = {"n": 0, "wins": 0, "avg_miss": np.nan, "avg_miss_simple": np.nan, "direction": np.nan, "big_n": 0, "big_wins": 0}
        for tag, name in (("named", named), ("solo", solo)):
            a = dh.score(F[name], actual, naive, allm) or blank
            e = dh.score(F[name], actual, naive, allm & nc) or blank
            hh = (dh.score(F[name], actual, naive, hold) if dh.SHOW_HOLDOUT else None) or blank
            ho = (dh.score(F[name], actual, other, hold) if dh.SHOW_HOLDOUT else None) or blank
            V_rows.append({"company": c, "which": tag, "forecaster": name, "simple": nm, "tested": a["n"], "wins": a["wins"], "miss": a["avg_miss"],
                           "miss_simple": a["avg_miss_simple"], "direction": a["direction"], "big_n": a["big_n"], "big_wins": a["big_wins"],
                           "ex_n": e["n"], "ex_wins": e["wins"], "ex_miss": e["avg_miss"], "ex_miss_simple": e["avg_miss_simple"],
                           "hold_n": hh["n"], "hold_wins": hh["wins"], "hold_miss": hh["avg_miss"], "hold_miss_simple": hh["avg_miss_simple"],
                           "hold_direction": hh["direction"], "hold_miss_other_simple": ho["avg_miss_simple"],
                           "verdict": verdict(a["n"], a["wins"], a["avg_miss"], a["avg_miss_simple"], e["n"], e["wins"], e["avg_miss"], e["avg_miss_simple"],
                                              hh["n"], hh["wins"], hh["avg_miss"], hh["avg_miss_simple"])})
            if tag == "named" and a["n"] >= 12:
                from scipy.stats import binom
                chance.append((1 - binom.cdf(int(np.ceil(0.7 * a["n"])) - 1, a["n"], 0.5)) * (1 - binom.cdf(4, max(hh["n"], 1), 0.5)))
        for h in sorted(H, reverse=True):                           # timeline of the named forecast
            fc = H[h][FC[c][named]].where(tested)
            for era, em in {"before holdout": pre, **({"holdout": hold, "all tested": allm} if dh.SHOW_HOLDOUT else {})}.items():
                s = dh.score(fc, actual, naive, em)
                if s:
                    tl.append({"company": c, "days_before": h, "era": era, "n": s["n"], "wins": s["wins"], "avg_miss": s["avg_miss"],
                               "avg_miss_simple": s["avg_miss_simple"], "europe_months_public": round(float(H[h].acea_months[em].mean()), 2),
                               "germany_months_public": round(float(H[h].kba_months[em].mean()), 2)})
        last = m[MAIN[c] + "_last_month_public"]
        for lab, mask in (("recorded release dates only", tested & ~m.release_estimated), ("all tested", tested)):
            d = (m.release_date - last)[mask & (m.period_end < lim)].dt.days
            print(f"  days from the last input becoming public to the release ({lab}): median {d.median()}, range {d.min()} to {d.max()}, n={len(d)}; "
                  f"months public at release: median {m[MAIN[c] + '_months'][mask].median()}")
        fo.append(pd.DataFrame({"company": comp, "period_end": per, "actual": actual, "simple": naive, **F})[allm])
    Vd = pd.DataFrame(V_rows)
    print("\n=== Named forecasters and solo ===")
    print(Vd.drop(columns="forecaster").to_string(index=False))
    print(Vd[["company", "which", "forecaster"]].to_string(index=False))
    print(f"Companies expected to clear the win-count bars by chance: {sum(chance):.2f} of {len(chance)}")
    T = pd.DataFrame(tl)
    print("\n=== Timeline: named forecast by days before the release ===")
    print(T.to_string(index=False))
    tag = "" if dh.SHOW_HOLDOUT else "_no_holdout"
    pd.concat(S_all).to_csv(HERE / f"summary_new{tag}.csv", index=False)
    Vd.to_csv(HERE / f"verdicts_new{tag}.csv", index=False)
    T.to_csv(HERE / f"timeline_new{tag}.csv", index=False)
    pd.concat(fo).round(2).to_csv(HERE / f"forecasts_new{tag}.csv", index=False)


if __name__ == "__main__":
    main()
