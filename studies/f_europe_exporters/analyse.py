"""Deep test, European exporters: does customs export data forecast the reported figure before the release?

Run:  .venv/Scripts/python -I studies/f_europe_exporters/analyse.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/f_europe_exporters/analyse.py                (scores the holdout once)

Reads features.csv (see features.py). Each company is tested on its own with one shared code path.
Figure: year-on-year growth of the reported figure (%). The solo signal is the customs readings public three days
before the release, scaled to a full quarter, times the last known ratio of reported figure to customs.
Every other ratio forecaster is an adjustment y to it: growth forecast = (1 + solo growth) * exp(y) - 1; y = 0 is solo.

Fixed before any results (see deep_results.md):
  simple forecasts   same growth as last quarter / same as a year ago; the harder one is chosen before the holdout
  no-fit forecasters solo; four-quarter average ratio; growth of the latest three public months (timing: no ratio, a
                     window that ends one or two months early); the price-side series in place of the main one
  fitted             destination mix; own history; price or exchange rate (least squares, 12+ quarters); ridge and
                     lasso on all inputs (16+ quarters). No tree models (single companies).
  steadiness rule    fitted models are run only if the ratio moves 8% a quarter or less (median, before the holdout)
                     and there are at least 12 tested quarters before the holdout; otherwise only no-fit forecasters
  named forecaster   solo if the ratio moves 5% a quarter or less, otherwise the four-quarter average ratio; a challenger
                     replaces it only if it beats it on both views (all, outside 2020-23) by at least 5% of the miss
  views              quarters outside 2020-2023 are scored with models fitted on everything earlier (too few to refit)
  holdout            each company's last eight quarters
  Stage 0 verdicts   companies whose customs line is confidential or whose history could not be read are scored for
                     information only (STAGE0 below)
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
STEADY_LIMIT, SMOOTH_LIMIT, MARGIN = 0.08, 0.05, 0.05
SOLO, AVG4, RECENT, PRICE = "solo: customs x last ratio (no-fit)", "four-quarter average ratio (no-fit)", "timing: growth of latest three public months (no-fit)", "price side: other customs measure x last ratio (no-fit)"
NAMES = {"asml": "ASML (net system sales)", "mowi": "Mowi (harvest volume)", "novo": "Novo Nordisk (US sales)", "ferrari": "Ferrari (shipments)"}
STAGE0 = {"novo": "not testable: Denmark keeps its insulin and hormone-medicine export lines, and the destination of most pharmaceutical exports, confidential",
          "mowi": "not testable: only 2019 to Q3 2022 of the harvest figure could be read by script (15 quarters with growth, none recent)",
          "remy": "not testable: the reported history was not collected (the site's feed refused the script)"}
FITTED = {"destination mix (least squares)": ["d_dest", "d_top"], "own history (least squares)": ["lag1", "gap4"], "price or exchange rate (least squares)": ["px"]}


def to_growth(solo, yhat):
    return ((1 + solo / 100) * np.exp(np.clip(yhat, -1, 1)) - 1) * 100


def corr(a, b, mask):
    ok = mask & a.notna() & b.notna()
    return round(float(np.corrcoef(a[ok], b[ok])[0, 1]), 2) if ok.sum() >= 6 and a[ok].std() > 0 and b[ok].std() > 0 else np.nan


def verdict(a, x, h):
    if a is None or a.n < 8:
        return "not testable"
    if a.n < 12:
        return "promising but too few quarters to trust" if a.avg_miss < a.avg_miss_simple else "skip"
    better = a.avg_miss < a.avg_miss_simple and (x is None or x.avg_miss < x.avg_miss_simple)
    reliable = a.win_share >= 0.7 and (x is None or x.win_share >= 0.7)
    hold_ok = h is not None and h.wins >= 0.625 * h.n and h.avg_miss < h.avg_miss_simple
    if better and reliable and hold_ok:
        return "worth building"
    return "build with caution" if better else "skip"


def one_company(co, f, rng):
    print("\n" + "=" * 110 + f"\n{co}: {NAMES[co]}" + (f"   [Stage 0: {STAGE0[co]}]" if co in STAGE0 else "") + "\n" + "=" * 110)
    H = {h: g.sort_values("period_end").reset_index(drop=True) for h, g in f.groupby("h")}
    m = H[3]
    per = m.period_end.dt.strftime("%Y-%m-%d")
    actual = m.growth.where(~m.scope.fillna("").str.startswith("exclude"))
    solo, zero, y = m.solo, pd.Series(0.0, index=m.index), m.y
    gap = m.period_end.diff().dt.days
    last_g = m.growth.shift(1).where(gap.between(85, 95))
    usable = actual.notna() & solo.notna() & last_g.notna() & (per >= "2015")
    all_p = sorted(per[usable].unique())
    if len(all_p) < 10:
        print("too few usable quarters:", len(all_p))
        return [], [], [], None
    pre, hold = dh.split_holdout(all_p)
    in_pre, in_hold, nc = per.isin(pre), per.isin(hold), dh.not_covid(per)
    nname, naive, nmiss = dh.harder_naive(actual, {"same growth as last quarter": last_g, "same as a year ago": zero}, in_pre & usable)
    other_name = [k for k in nmiss if k != nname][0]
    other = last_g if other_name.startswith("same growth") else zero
    print(f"usable quarters {len(all_p)}: {all_p[0]} to {all_p[-1]}; holdout {hold[0]} to {hold[-1]}; before the holdout {len(pre)} ({int((in_pre & nc & usable).sum())} outside 2020-23)")
    print("Stage 1, simple forecasts before the holdout (average miss, points):", {k: round(v, 2) for k, v in nmiss.items()}, "->", nname)

    # ---------------- first check: does customs see the company?
    cg = (m.full_main / m.full_main.shift(4) - 1).where(m.period_end.diff(4).dt.days.between(360, 370)) * 100
    dv, dc = np.log(m.value).diff().where(gap.between(85, 95)), np.log(m.full_main).diff().where(gap.between(85, 95))
    seen = []
    for tag, mask in (("before holdout", in_pre | (per < pre[0])), ("before holdout, outside 2020-23", (in_pre | (per < pre[0])) & nc)) + \
            ((("all", per.notna()), ("holdout", in_hold)) if dh.SHOW_HOLDOUT else ()):
        yy, rr = y[mask].dropna(), m.ratio[mask].dropna()
        seen.append({"company": co, "quarters": tag, "n": int(len(rr)), "ratio_median": round(float(rr.median()), 3) if len(rr) else np.nan,
                     "ratio_first4": round(float(rr.iloc[:4].mean()), 3) if len(rr) else np.nan, "ratio_last4": round(float(rr.iloc[-4:].mean()), 3) if len(rr) else np.nan,
                     "ratio_move_median_pct": round(float(yy.abs().median() * 100), 1) if len(yy) else np.nan,
                     "growth_surprise_median_pts": round(float((actual - naive)[mask & usable].abs().median()), 1),
                     "corr_yoy_growth": corr(m.growth, cg, mask), "corr_qoq_change": corr(dv, dc, mask)})
    seen = pd.DataFrame(seen)
    print("\nFirst check: does customs see the company?")
    print(seen.to_string(index=False))
    move = seen.ratio_move_median_pct.iloc[0]
    kept = bool(move <= STEADY_LIMIT * 100 and len(pre) >= 12 and co not in STAGE0)
    base = SOLO if move <= SMOOTH_LIMIT * 100 else AVG4
    print(f"ratio moves {move}% a quarter -> fitted models {'run' if kept else 'NOT run (no-fit forecasters only)'}; no-fit forecaster named in advance: {base}")

    # ---------------- forecasters
    yh, F = {SOLO: zero.copy(), AVG4: m.a_avg4.fillna(0.0)}, {}
    if "a_price" in m and m.a_price.notna().sum() > 8:
        yh[PRICE] = m.a_price.fillna(0.0)
    imp = {}
    if kept:
        lin = dh.linear_models()
        specs = {k: (v, dh.ols, 12) for k, v in FITTED.items() if all(c in m and m[c].notna().sum() > 12 for c in v)}
        full = [c for c in ("d_dest", "d_top", "lag1", "gap4", "px") if c in m and m[c].notna().sum() > 12]
        specs["all inputs: ridge"] = (full, lin["ridge"], 16)
        specs["all inputs: lasso"] = (full, lin["lasso"], 16)
        for name, (cols, mk, mtp) in specs.items():
            imp[name] = []
            yh[name] = dh.walk_forward(y, m[cols].fillna(0.0), zero, per, all_p, mk, min_train_periods=mtp, fallback=zero, keep_importance=imp[name])
    F = {k: to_growth(solo, v) for k, v in yh.items()}
    F[RECENT] = m.recent_growth
    F["simple: " + nname] = naive
    base_f = F[base]

    # ---------------- scoring
    tested = usable & naive.notna()
    eras = {"before holdout": tested & in_pre, "before holdout, outside 2020-23": tested & in_pre & nc,
            "2015-2019": tested & (per < "2020"), "2020-2023": tested & ~nc, "2024 before holdout": tested & in_pre & (per >= "2024")}
    if dh.SHOW_HOLDOUT:
        eras.update({"all tested": tested, "outside 2020-23": tested & nc, "holdout": tested & in_hold})
    rows = []
    for name in F:
        for era, em in eras.items():
            a, b, o = dh.score(F[name], actual, naive, em), dh.score(F[name], actual, F[SOLO], em), dh.score(F[name], actual, other, em)
            if a:
                rows.append({"company": co, "forecaster": name, "era": era, **a, "wins_v_solo": b["wins"], "miss_solo": b["avg_miss_simple"],
                             "wins_v_other_simple": o["wins"] if o else np.nan, "miss_other_simple": o["avg_miss_simple"] if o else np.nan})
    S = pd.DataFrame(rows)

    def cell(name, era):
        r = S[(S.forecaster == name) & (S.era == era)]
        return None if r.empty else r.iloc[0]

    def table(era_list):
        out = pd.DataFrame(index=list(F), columns=era_list, dtype=object)
        for n in F:
            for e in era_list:
                r = cell(n, e)
                out.loc[n, e] = "" if r is None else f"{r.wins}/{r.n} {r.avg_miss:.1f}v{r.avg_miss_simple:.1f} | v solo {r.wins_v_solo}/{r.n} d{r.direction:.2f}"
        return out
    print("\nCell: wins v simple / quarters, miss v simple's | wins v solo, direction")
    print(table(["before holdout", "before holdout, outside 2020-23", "2015-2019", "2020-2023"]).to_string())

    # ---------------- name the forecaster (before the holdout)
    rank = pd.DataFrame({"miss_all": {n: cell(n, "before holdout").avg_miss for n in yh if cell(n, "before holdout") is not None},
                         "miss_ex": {n: (cell(n, "before holdout, outside 2020-23").avg_miss if cell(n, "before holdout, outside 2020-23") is not None else np.nan) for n in yh}})
    rank.loc[RECENT] = [cell(RECENT, "before holdout").avg_miss, cell(RECENT, "before holdout, outside 2020-23").avg_miss if cell(RECENT, "before holdout, outside 2020-23") is not None else np.nan]
    b_all, b_ex = rank.miss_all[base], rank.miss_ex[base]
    rank["beats_named_by_5pct_both"] = (rank.miss_all <= b_all * (1 - MARGIN)) & (rank.miss_ex <= b_ex * (1 - MARGIN))
    rank["avg_rank"] = (rank.miss_all.rank() + rank.miss_ex.rank()) / 2
    ch = rank[rank.beats_named_by_5pct_both & (rank.index != base)]
    named = ch.avg_rank.idxmin() if len(ch) and len(pre) >= 12 else base
    print("\nRanking before the holdout:")
    print(rank.sort_values("avg_rank").round(2).to_string())
    dh.frozen_choices(company=co, target="year-on-year growth of the reported figure; fitted models forecast the change in log(reported / customs)",
                      harder_simple_forecast=nname, ratio_move_pct=move, fitted_models_run=kept, no_fit_named_in_advance=base, full_lead_forecaster=named,
                      peer_forecaster="none (no peer or earlier company disclosure was collected)",
                      rule=f"a challenger replaces the no-fit forecaster only if it beats it on both views by {MARGIN:.0%}; those that did: {list(ch.index) or 'none'}",
                      holdout=f"{hold[0]} to {hold[-1]}", versions=f"{len(F) - 1} forecasters")
    S["named"] = np.where(S.forecaster == named, "full", "")

    # ---------------- lead and timeline
    lead_s = (m.release_date - m.last_public).dt.days[tested]
    late = (m.last_sub_public - m.release_date).dt.days[tested]
    print(f"\nLead by script: the newest reading used was public a median {lead_s.median():.0f} days before the release (minimum {lead_s.min():.0f}); "
          f"readings of the quarter public then: {m.n_public[tested].mean():.2f} of {m.n_total.iloc[0]} on average; "
          f"the quarter's last reading arrives a median {late.median():.0f} days AFTER the release" if late.median() > 0 else
          f"\nLead by script: the quarter's customs readings are complete a median {-late.median():.0f} days before the release (minimum {-late.max():.0f}); "
          f"readings public at the release: {m.n_public[tested].mean():.2f} of {m.n_total.iloc[0]}")
    tl = []
    adj = {SOLO: lambda hh: 0.0, AVG4: lambda hh: hh.a_avg4.fillna(0.0)}.get(named if named in (SOLO, AVG4) else base)
    for h in (60, 30, 14, 3):
        g = to_growth(H[h].solo, adj(H[h])).fillna(H[h].recent_growth).fillna(naive)
        for era, em in (("before holdout", tested & in_pre), ("before holdout, outside 2020-23", tested & in_pre & nc)) + \
                ((("all tested", tested), ("outside 2020-23", tested & nc), ("holdout", tested & in_hold)) if dh.SHOW_HOLDOUT else ()):
            a = dh.score(g, actual, naive, em)
            if a:
                tl.append({"company": co, "days_before": h, "era": era, "n": a["n"], "wins": a["wins"], "avg_miss": a["avg_miss"], "avg_miss_simple": a["avg_miss_simple"],
                           "readings_public_avg": round(float(H[h].n_public[em].mean()), 2), "by_hand_avg": round(float(H[h].n_public_hand[em].mean()), 2)})
    tl = pd.DataFrame(tl)
    print("\nTimeline: the no-fit forecast as it stood N days before the release (average miss; falls back to the latest-three-months growth, then the simple forecast, when no month is public)")
    print(tl.pivot_table(index="days_before", columns="era", values="avg_miss").sort_index(ascending=False).to_string())
    print(tl[tl.era == "before holdout"].set_index("days_before")[["readings_public_avg", "by_hand_avg"]].T.to_string())

    # ---------------- holdout run and verdict
    V = []
    if dh.SHOW_HOLDOUT:
        print("\nHoldout run:")
        print(table(["all tested", "outside 2020-23", "holdout"]).to_string())
        for n in dict.fromkeys([SOLO, named]):
            for e in ("all tested", "outside 2020-23", "holdout"):
                r = cell(n, e)
                if r is not None:
                    print(f"  {n[:44]:44s} {e:16s} big moves {r.big_wins}/{r.big_n} (miss {r.big_miss} v {r.big_miss_simple}); v the other simple forecast ({other_name}) {int(r.wins_v_other_simple)}/{r.n}, {r.avg_miss} v {r.miss_other_simple}")
        for n2 in ("all inputs: ridge", "all inputs: lasso"):
            lst = [v for t, v in imp.get(n2, []) if v]
            if lst:
                print("  weights,", n2, dict(pd.DataFrame(lst).mean().round(2)))
    gm = tested.values
    flips = rng.random((20000, int(gm.sum()))) < 0.5
    ex_i, ho_i = nc[tested].values, in_hold[tested].values
    chance = float(((flips.mean(axis=1) >= 0.7) & (flips[:, ex_i].mean(axis=1) >= 0.7) & (flips[:, ho_i].sum(axis=1) >= 0.625 * ho_i.sum())).mean()) if ex_i.sum() else 0.0
    for which, name in dict.fromkeys([("solo", SOLO), ("named", named)]):
        a, x, h, b = cell(name, "all tested"), cell(name, "outside 2020-23"), cell(name, "holdout"), cell(name, "before holdout")
        src = a if dh.SHOW_HOLDOUT else b
        vs = lambda r: None if r is None else pd.Series({"n": r.n, "wins": r.wins_v_solo, "win_share": r.wins_v_solo / r.n, "avg_miss": r.avg_miss, "avg_miss_simple": r.miss_solo})  # noqa: E731
        V.append({"company": co, "name": NAMES[co], "which": which, "forecaster": name, "tested": src.n, "wins": src.wins, "miss": src.avg_miss, "miss_simple": src.avg_miss_simple,
                  "direction": src.direction, "big_wins": src.big_wins, "big_n": src.big_n,
                  **{f"ex_{k}": (x[k2] if x is not None else None) for k, k2 in (("n", "n"), ("wins", "wins"), ("miss", "avg_miss"), ("miss_simple", "avg_miss_simple"))},
                  **{f"hold_{k}": (h[k2] if h is not None else None) for k, k2 in (("n", "n"), ("wins", "wins"), ("miss", "avg_miss"), ("miss_simple", "avg_miss_simple"), ("wins_v_solo", "wins_v_solo"), ("miss_solo", "miss_solo"))},
                  "ratio_move_pct": move, "readings_public_at_release": round(float(m.n_public[tested].mean()), 2), "lead_days_script": float(lead_s.median()),
                  "chance_of_clearing_all_bars": round(chance, 3),
                  "verdict_by_rule": verdict(a, x, h) if dh.SHOW_HOLDOUT else "(holdout hidden)",
                  "verdict": (STAGE0[co].split(":")[0] if co in STAGE0 else verdict(a, x, h)) if dh.SHOW_HOLDOUT else "(holdout hidden)",
                  "verdict_v_solo": verdict(vs(a), vs(x), vs(h)) if dh.SHOW_HOLDOUT and name != SOLO else "", "stage0_note": STAGE0.get(co, "")})
    out = m[["company", "period_end", "release_date", "growth", "n_public", "ratio", "y"]].copy()
    out["simple"], out["solo"], out["named"] = naive, F[SOLO], F[named]
    out = out[per.isin(all_p if dh.SHOW_HOLDOUT else pre)].round(3)
    return S, V, tl, (seen, out)


def main():
    f = pd.read_csv(HERE / "features.csv", parse_dates=["period_end", "release_date", "asof", "last_public", "last_sub_public"])
    rng = np.random.default_rng(0)
    S, V, T, seen, fc = [], [], [], [], []
    for co in NAMES:
        if co in set(f.company):
            s, v, t, extra = one_company(co, f[f.company == co], rng)
            if extra is not None:
                S.append(s), V.extend(v), T.append(t), seen.append(extra[0]), fc.append(extra[1])
    pd.concat(S).to_csv(HERE / "summary.csv", index=False)
    V = pd.DataFrame(V)
    V.to_csv(HERE / "verdicts.csv", index=False)
    pd.concat(T).to_csv(HERE / "timeline.csv", index=False)
    pd.concat(seen).to_csv(HERE / "sees_company.csv", index=False)
    pd.concat(fc).to_csv(HERE / "forecasts.csv", index=False)
    print("\n=== Verdicts ===")
    print(V.drop(columns=["name", "stage0_note"]).to_string(index=False))
    if dh.SHOW_HOLDOUT:
        ch = V[(V.which == "solo") & ~V.company.isin(STAGE0)].chance_of_clearing_all_bars.sum()
        print(f"\nCompanies expected to clear all three win-count bars if every quarter were a coin toss: {ch:.3f} (of {int((~V[V.which == 'solo'].company.isin(STAGE0)).sum())} tested in full)")


if __name__ == "__main__":
    main()
