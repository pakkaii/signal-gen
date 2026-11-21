"""Pooled deep test, Brazilian exporters: do customs records forecast reported sales volume?

Run:  .venv/Scripts/python -I studies/f_brazil_exporters/analyse.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/f_brazil_exporters/analyse.py                (scores the holdout once)

Reads features.csv (see features.py). Figure: year-on-year growth of each company's reported volume (%).
The solo signal is customs tonnes for the quarter times last quarter's ratio of reported volume to customs.
Every other forecaster is an adjustment y to it: growth forecast = (1 + solo growth) * exp(y) - 1; y = 0 is solo.

Fixed before any results (see deep_results.md):
  simple forecasts   same growth as last quarter / same as a year ago; the harder one is chosen before the holdout
  steadiness rule    a company stays in the pooled models only if its ratio to customs moves by 8% a quarter or
                     less (median, before the holdout) and it has at least 12 quarters with growth
  no-fit forecasters solo; four-quarter average ratio; window one month earlier; unshared municipalities only;
                     national product; customs growth on last year's figure; peer's ratio movement
  fitted (Stage 2)   split and destination; timing; own history; PortWatch; peer (least squares, 12+ quarters)
  Stage 3            ridge, lasso, boosting and their average on all inputs (16+ quarters), without and with the peer
  views              all tested quarters; outside 2020-2023 (too few such quarters to refit, so models fitted on
                     everything earlier are scored there, as the protocol allows)
  holdout            last eight calendar quarters; the solo signal is the named full-lead forecaster unless a
                     challenger beats it on both views by at least 5% of the miss
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import deep_helpers as dh  # noqa: E402
import common as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
STEADY_LIMIT, MARGIN = 0.08, 0.05
SOLO = "solo: customs x last ratio (no-fit)"
INPUTS = {"split and destination (least squares)": ["d_china", "d_own"], "timing: late and carried cargo (least squares)": ["late", "carry"],
          "own history: ratio reverts (least squares)": ["lag1", "gap4"], "PortWatch port tonnes (least squares)": ["pw_gap"]}
NOFIT = {"own history: four-quarter average ratio (no-fit)": "a_avg4", "timing: window one month earlier (no-fit)": "a_shift",
         "split: unshared municipalities only (no-fit)": "a_own", "sector: national product exports (no-fit)": "a_national",
         "customs growth on last year's figure (no-fit)": "a_growth"}


def to_growth(solo, yhat):
    return ((1 + solo / 100) * np.exp(np.clip(yhat, -1, 1)) - 1) * 100


def corr(a, b, mask):
    ok = mask & a.notna() & b.notna()
    return round(float(np.corrcoef(a[ok], b[ok])[0, 1]), 2) if ok.sum() >= 6 and a[ok].std() > 0 and b[ok].std() > 0 else np.nan


def main():
    f = pd.read_csv(HERE / "features.csv", parse_dates=["period_end", "release_date", "asof", "customs_public", "peer_release"])
    f["scope"] = f.scope.fillna("")
    rev = f[f.company == "minerva_rev"].copy()
    f = f[f.company != "minerva_rev"]
    H = {h: g.sort_values(["period_end", "company"]).reset_index(drop=True) for h, g in f.groupby("h")}
    m = H[3]
    per, comp = m.period_end.dt.strftime("%Y-%m-%d"), m.company
    COMP = sorted(comp.unique())
    excl = m.scope.str.startswith("exclude")
    actual = m.growth.where(~excl)
    y = m.y.where(~excl & ~excl.groupby(comp).shift(1, fill_value=False))     # no ratio step into or out of an excluded quarter
    solo, zero = m.solo, pd.Series(0.0, index=m.index)
    nc = dh.not_covid(per)

    # ------------------------------------------------ periods, holdout, simple forecasts
    all_p = sorted(per.unique())
    pre, hold = dh.split_holdout(all_p)
    in_pre, in_hold = per.isin(pre), per.isin(hold)
    last_g = m.groupby("company").growth.shift(1)
    usable = actual.notna() & solo.notna() & last_g.notna()
    nname, naive, nmiss = dh.harder_naive(actual, {"same growth as last quarter": last_g, "same as a year ago": zero}, in_pre & usable)
    other_name = [k for k in nmiss if k != nname][0]
    other = last_g if other_name.startswith("same growth") else zero
    print(f"Panel: {len(m)} company-quarters, {per.min()} to {per.max()}; usable (growth, solo and last growth known): {int(usable.sum())}")
    print(f"Holdout: {hold[0]} to {hold[-1]}")
    print("Stage 1, simple forecasts before the holdout (average miss, points):", {k: round(v, 2) for k, v in nmiss.items()}, "->", nname)
    print("  outside 2020-23:", {k: round(float((v - actual)[in_pre & nc & usable].abs().mean()), 2) for k, v in {"last quarter": last_g, "year ago": zero}.items()})

    # ------------------------------------------------ first check: does customs see the company? (before the holdout)
    seen = []
    dval = np.log(m.value) - np.log(m.groupby("company").value.shift(1))
    for co in COMP:
        for tag, mask in (("before holdout", in_pre), ("before holdout, outside 2020-23", in_pre & nc)) + ((("all", per.notna()), ("holdout", in_hold)) if dh.SHOW_HOLDOUT else ()):
            k = (comp == co) & mask & ~excl
            yy = y[k].dropna()
            seen.append({"company": co, "quarters": tag, "n": int(k.sum()), "ratio_median": round(float(m.ratio[k].median()), 3),
                         "ratio_move_median_pct": round(float(yy.abs().median() * 100), 1) if len(yy) else np.nan,
                         "ratio_move_mean_pct": round(float(yy.abs().mean() * 100), 1) if len(yy) else np.nan,
                         "n_moves": len(yy),
                         "corr_yoy_growth": corr(m.growth, m.customs_growth, k), "corr_qoq_change": corr(dval, dval - m.y, k & y.notna()),
                         "corr_yoy_national": corr(m.growth, m.national_growth, k), "corr_yoy_portwatch": corr(m.growth, m.pw_growth, k),
                         "corr_ratio_move_v_pw_gap": corr(y, m.pw_gap, k)})
    seen = pd.DataFrame(seen)
    seen.to_csv(HERE / "sees_company.csv", index=False)
    print("\n=== First check: does customs see the company? ===")
    print(seen.to_string(index=False))
    s0 = seen[seen.quarters == "before holdout"].set_index("company")
    n_growth = actual[in_pre | in_hold].groupby(comp).count()
    kept = [c for c in COMP if s0.ratio_move_median_pct[c] <= STEADY_LIMIT * 100 and n_growth[c] >= 12]
    dropped = {c: ("ratio moves %.1f%% a quarter" % s0.ratio_move_median_pct[c] if s0.ratio_move_median_pct[c] > STEADY_LIMIT * 100
                   else "only %d quarters with growth" % n_growth[c]) for c in COMP if c not in kept}
    print("kept in the pooled models:", kept, "| dropped:", dropped)
    pooled = comp.isin(kept)

    # ------------------------------------------------ forecasters (as adjustments y to the solo signal)
    for h in H:
        for c in kept:
            H[h]["co_" + c] = (H[h].company == c).astype(float)
    CO = ["co_" + c for c in kept]
    pw_ok = corr(y, m.pw_gap, in_pre & pooled)
    pw_keep = bool(pd.notna(pw_ok) and pw_ok >= 0.05)
    print(f"PortWatch gap v ratio movement, pooled, before the holdout: {pw_ok} -> {'kept' if pw_keep else 'dropped'} for Stage 3")
    FULL = ["d_china", "d_own", "late", "carry", "lag1", "gap4"] + (["pw_gap"] if pw_keep else []) + CO
    lin, tree = dh.linear_models(), dh.tree_models()
    cls = {SOLO: "full"}
    yh = {SOLO: zero.copy()}
    for name, col in NOFIT.items():
        yh[name], cls[name] = m[col].fillna(0.0), "full"
    yh["peer: same-product company's ratio movement (no-fit)"] = H[1].a_peer.fillna(0.0)
    cls["peer: same-product company's ratio movement (no-fit)"] = "peer"
    specs = {k: ("full", 3, v, dh.ols, 12) for k, v in INPUTS.items()}
    specs["peer: ratio movement, fitted (least squares)"] = ("peer", 1, ["peer_y", "has_peer"], dh.ols, 12)
    for h in H:
        H[h]["has_peer"] = H[h].peer_y.notna().astype(float)
    for k in ("ridge", "lasso"):
        specs[f"all inputs: {k}"] = ("full", 3, FULL, lin[k], 16)
        specs[f"all inputs with peer: {k}"] = ("peer", 1, FULL + ["peer_y", "has_peer"], lin[k], 16)
    specs["all inputs: boosting"] = ("full", 3, FULL, tree["boost"], 16)
    imp = {}
    for name, (c, h, cols, mk, mtp) in specs.items():
        cls[name], imp[name] = c, []
        X = H[h][cols].fillna(0.0)
        if cols == ["pw_gap"]:
            X = H[h][cols]                                      # no PortWatch before 2019: no forecast, falls back to solo
        yh[name] = dh.walk_forward(y, X, zero, per, all_p, mk, train_mask=pooled, min_train_periods=mtp, fallback=zero,
                                   keep_importance=imp[name]).where(pooled, 0.0)
    yh["all inputs: average of ridge and boosting"] = (yh["all inputs: ridge"] + yh["all inputs: boosting"]) / 2
    cls["all inputs: average of ridge and boosting"] = "full"
    F = {k: to_growth(solo, v) for k, v in yh.items()}
    F["simple: " + nname] = naive
    solo_f = F[SOLO]

    # ------------------------------------------------ scoring
    tested = usable & naive.notna()
    eras = {"before holdout": tested & in_pre, "before holdout, outside 2020-23": tested & in_pre & nc,
            "2015-2019": tested & (per < "2020"), "2020-2023": tested & ~nc, "2024 before holdout": tested & in_pre & (per.str[:4] == "2024")}
    if dh.SHOW_HOLDOUT:
        eras.update({"all tested": tested, "outside 2020-23": tested & nc, "holdout": tested & in_hold})
    groups = [("ALL", pooled)] + [(c, comp == c) for c in COMP]
    rows = []
    for name in F:
        for era, em in eras.items():
            for g, gm in groups:
                a, b = dh.score(F[name], actual, naive, em & gm), dh.score(F[name], actual, solo_f, em & gm)
                o = dh.score(F[name], actual, other, em & gm)
                if a:
                    rows.append({"forecaster": name, "lead": cls.get(name, "simple"), "era": era, "group": g, **a,
                                 "wins_v_solo": b["wins"], "miss_solo": b["avg_miss_simple"], "big_wins_v_solo": b["big_wins"], "big_n_v_solo": b["big_n"],
                                 "wins_v_other_simple": o["wins"] if o else np.nan, "miss_other_simple": o["avg_miss_simple"] if o else np.nan,
                                 "median_miss": round(float((F[name] - actual)[em & gm].abs().median()), 2)})
    S = pd.DataFrame(rows)

    def cell(name, era, g="ALL"):
        r = S[(S.forecaster == name) & (S.era == era) & (S.group == g)]
        return None if r.empty else r.iloc[0]

    def table(era_list, g="ALL", names=None):
        names = names or list(F)
        out = pd.DataFrame(index=names, columns=era_list, dtype=object)
        for n in names:
            for e in era_list:
                r = cell(n, e, g)
                out.loc[n, e] = "" if r is None else f"{r.wins}/{r.n} {r.avg_miss:.1f}v{r.avg_miss_simple:.1f} | v solo {r.wins_v_solo}/{r.n} ({r.miss_solo:.1f}) d{r.direction:.2f}"
        return out
    print(f"\n=== Kept companies together ({', '.join(kept)}). Cell: wins v simple / rows, miss v simple's | wins v solo (solo's miss), direction ===")
    print(table(["before holdout", "before holdout, outside 2020-23", "2015-2019", "2020-2023"]).to_string())
    print("\n=== Solo signal by company, before the holdout ===")
    print(pd.DataFrame({c: table(["before holdout", "before holdout, outside 2020-23"], c, [SOLO]).iloc[0] for c in COMP}).T.to_string())

    # ------------------------------------------------ name the forecasters (before the holdout)
    rank = pd.DataFrame({"lead": pd.Series(cls)})
    rank["miss_all"] = [cell(n, "before holdout").avg_miss for n in rank.index]
    rank["miss_ex"] = [cell(n, "before holdout, outside 2020-23").avg_miss for n in rank.index]
    s_all, s_ex = rank.miss_all[SOLO], rank.miss_ex[SOLO]
    rank["beats_solo_by_5pct_both"] = (rank.miss_all <= s_all * (1 - MARGIN)) & (rank.miss_ex <= s_ex * (1 - MARGIN))
    rank["avg_rank"] = (rank.miss_all.rank() + rank.miss_ex.rank()) / 2
    print("\n=== Ranking before the holdout (average miss on both views) ===")
    print(rank.sort_values("avg_rank").round(2).to_string())
    ch = rank[(rank.lead == "full") & rank.beats_solo_by_5pct_both & (rank.index != SOLO)]
    named = {"full": ch.avg_rank.idxmin() if len(ch) else SOLO, "peer": rank[rank.lead == "peer"].avg_rank.idxmin()}
    dh.frozen_choices(
        target="year-on-year growth of reported volume; models fit the change in log(reported / customs)",
        harder_simple_forecast=nname, kept_companies=", ".join(kept), dropped="; ".join(f"{k}: {v}" for k, v in dropped.items()) or "none",
        full_lead_forecaster=named["full"], peer_forecaster=named["peer"],
        rule=f"solo is named unless a full-lead challenger beats it on both views by {MARGIN:.0%}; challengers that did: {list(ch.index) or 'none'}",
        inputs_stage3=", ".join(FULL), models="least squares (12+ quarters); ridge/lasso with shrinkage searched in each training window, boosting 50x2 at 0.05 (16+ quarters)",
        holdout=f"{hold[0]} to {hold[-1]}", scope="quarters marked exclude in scope_changes.csv are never trained on or scored",
        versions=f"{len(F) - 1} forecasters")

    show = list(dict.fromkeys(["simple: " + nname, SOLO, named["full"], named["peer"]]))
    if dh.SHOW_HOLDOUT:
        print("\n=== Holdout run ===")
        print(table(["all tested", "outside 2020-23", "holdout"]).to_string())
        print("\nBy era (kept companies):")
        print(table(["2015-2019", "2020-2023", "2024 before holdout", "holdout"], names=show).to_string())
        print("\nSolo by company:")
        print(pd.DataFrame({c: table(["all tested", "outside 2020-23", "holdout"], c, [SOLO]).iloc[0] for c in COMP}).T.to_string())
        for alt in ("customs growth on last year's figure (no-fit)", "own history: four-quarter average ratio (no-fit)", "sector: national product exports (no-fit)"):
            print(f"\nNot named, for information, by company: {alt}")
            print(pd.DataFrame({c: table(["all tested", "outside 2020-23", "holdout"], c, [alt]).iloc[0] for c in COMP}).T.to_string())
        print("\nThe other simple forecast (" + other_name + "): solo's wins against it")
        for e in ("all tested", "outside 2020-23", "holdout"):
            r = cell(SOLO, e)
            print(f"  {e:18s} {int(r.wins_v_other_simple)}/{r.n}, miss {r.avg_miss} v {r.miss_other_simple}  (against {nname}: {r.wins}/{r.n}, {r.avg_miss} v {r.avg_miss_simple})")
        print("\nBig moves (top third by distance of the actual from the simple forecast):")
        for n in show[1:]:
            for e in ("all tested", "outside 2020-23", "holdout"):
                r = cell(n, e)
                print(f"  {n[:48]:48s} {e:16s} v simple {r.big_wins}/{r.big_n}, miss {r.big_miss} v {r.big_miss_simple}, direction {r.big_direction}; v solo {r.big_wins_v_solo}/{r.big_n_v_solo}")
    S["named"] = S.forecaster.map({v: k for k, v in named.items()}).fillna("")
    S.to_csv(HERE / "summary.csv", index=False)

    # ------------------------------------------------ lead and timeline
    lead = pd.DataFrame({"days_quarter_end_to_release": (m.release_date - m.period_end).dt.days.groupby(comp).median(),
                         "lead_days_median": (m.release_date - m.customs_public).dt.days.groupby(comp).median(),
                         "lead_days_min": (m.release_date - m.customs_public).dt.days.groupby(comp).min(),
                         "lead_days_holdout": (m.release_date - m.customs_public).dt.days[in_hold].groupby(comp[in_hold]).median(),
                         "peer_first_share": H[1].peer_y.notna().groupby(comp).mean().round(2),
                         "peer_lead_days": (H[1].release_date - H[1].peer_release).dt.days.groupby(comp).median()})
    print("\n=== Lead: days from the last customs month being public to the company's release ===")
    print(lead.to_string())
    tl = []
    for h in (60, 30, 14, 3):
        variants = {"solo, months in hand scaled up": H[h].solo.fillna(naive),
                    "solo, or the one-month-earlier window while the quarter is incomplete": H[h].solo.where(H[h].months_public == 3, H[h].shift_growth).fillna(H[h].solo).fillna(naive)}
        for vn, g in variants.items():
            for era, em in (("before holdout", tested & in_pre), ("before holdout, outside 2020-23", tested & in_pre & nc)) + \
                    ((("all tested", tested), ("outside 2020-23", tested & nc), ("holdout", tested & in_hold)) if dh.SHOW_HOLDOUT else ()):
                a = dh.score(g, actual, naive, em & pooled)
                tl.append({"version": vn, "days_before": h, "era": era, "n": a["n"], "wins": a["wins"], "avg_miss": a["avg_miss"], "avg_miss_simple": a["avg_miss_simple"],
                           "months_public_avg": round(float(H[h].months_public[em & pooled].mean()), 2)})
    tl = pd.DataFrame(tl)
    tl.to_csv(HERE / "timeline.csv", index=False)
    print("\n=== Timeline: the solo forecast as it stood N days before each release (average miss; kept companies) ===")
    print(tl.pivot_table(index=["version", "days_before"], columns="era", values="avg_miss").sort_index(ascending=[True, False]).to_string())
    print(tl[tl.era == "before holdout"].groupby("days_before").months_public_avg.first().to_string())

    # ------------------------------------------------ importance
    ir = []
    for n2 in ("all inputs: ridge", "all inputs: lasso", "all inputs: boosting"):
        lst = [v for t, v in imp[n2] if (dh.SHOW_HOLDOUT or t in pre) and v]
        if lst:
            for k, v in pd.DataFrame(lst).mean().sort_values(ascending=False).items():
                ir.append({"model": n2, "input": k, "share_of_weight": round(float(v), 3)})
    ir = pd.DataFrame(ir)
    ir.to_csv(HERE / "importance.csv", index=False)
    if len(ir):
        print("\n=== What the Stage 3 models used (average share of weight) ===")
        print(ir.groupby("model").head(6).to_string(index=False))

    # ------------------------------------------------ Minerva export revenue (second figure; no-fit only, not pooled)
    r3 = rev[rev.h == 3].sort_values("period_end").reset_index(drop=True)
    rper = r3.period_end.dt.strftime("%Y-%m-%d")
    ract = r3.growth.where(~r3.scope.str.startswith("exclude"))
    rlast = r3.growth.shift(1)
    rzero = pd.Series(0.0, index=r3.index)
    rok = ract.notna() & r3.solo.notna() & rlast.notna()
    rn_name, rnaive, rmiss = dh.harder_naive(ract, {"same growth as last quarter": rlast, "same as a year ago": rzero}, rok & rper.isin(pre))
    RF = {"customs value in reais x last ratio (solo)": r3.solo, "tonnes only": to_growth(r3.solo, r3.a_tonnes.fillna(0)),
          "dollars only (no exchange rate)": to_growth(r3.solo, r3.a_usd.fillna(0)), "national beef value in reais": to_growth(r3.solo, r3.a_national.fillna(0)),
          "four-quarter average ratio": to_growth(r3.solo, r3.a_avg4.fillna(0))}
    reras = {"before holdout": rok & rper.isin(pre), "before holdout, outside 2020-23": rok & rper.isin(pre) & dh.not_covid(rper)}
    if dh.SHOW_HOLDOUT:
        reras.update({"all tested": rok, "outside 2020-23": rok & dh.not_covid(rper), "holdout": rok & rper.isin(hold)})
    RS = dh.summarise(RF, ract, rnaive, reras)
    RS["group"] = "minerva_rev"
    yr = r3.y.where(~r3.scope.str.startswith("exclude"))
    print(f"\n=== Minerva export revenue (R$): no-fit forecasts against '{rn_name}' {({k: round(v, 1) for k, v in rmiss.items()})} ===")
    print(f"ratio to customs value: median {r3.ratio.median():.2f}; moves {yr[rper.isin(pre)].abs().median() * 100:.1f}% a quarter (median, before holdout); "
          f"growth correlation with customs value {corr(r3.growth, r3.customs_growth, rok & rper.isin(pre))}")
    print(dh.wide(RS, "minerva_rev").to_string())
    pd.concat([S, RS.assign(lead="revenue")]).to_csv(HERE / "summary.csv", index=False)

    # ------------------------------------------------ verdicts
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

    def v_solo(r):
        return None if r is None else pd.Series({"n": r.n, "wins": r.wins_v_solo, "win_share": r.wins_v_solo / r.n, "avg_miss": r.avg_miss, "avg_miss_simple": r.miss_solo})
    V = []
    rng = np.random.default_rng(0)
    for which, name in [("solo", SOLO)] + [(k, v) for k, v in named.items() if v != SOLO]:
        chance = 0.0
        for g in ["ALL"] + COMP:
            a, x, h, b = cell(name, "all tested", g), cell(name, "outside 2020-23", g), cell(name, "holdout", g), cell(name, "before holdout", g)
            src = a if dh.SHOW_HOLDOUT else b
            if src is None:
                V.append({"named": which, "forecaster": name, "company": g, "verdict": "not testable" if dh.SHOW_HOLDOUT else "(holdout hidden)"})
                continue
            if dh.SHOW_HOLDOUT and g != "ALL" and src.n >= 12:
                gm = tested & (comp == g)
                flips = rng.random((20000, int(gm.sum()))) < 0.5
                ex_i, ho_i = nc[gm].values, in_hold[gm].values
                chance += ((flips.mean(axis=1) >= 0.7) & (flips[:, ex_i].mean(axis=1) >= 0.7) & (flips[:, ho_i].sum(axis=1) >= 0.625 * ho_i.sum())).mean()
            V.append({"named": which, "forecaster": name, "company": g, "name": C.NAMES.get(g, "kept companies together"), "in_pooled_models": g in kept or g == "ALL",
                      "tested": src.n, "wins": src.wins, "miss": src.avg_miss, "miss_simple": src.avg_miss_simple, "direction": src.direction,
                      "big_wins": src.big_wins, "big_n": src.big_n, "wins_v_solo": src.wins_v_solo, "miss_solo": src.miss_solo,
                      **{f"ex_{k}": (x[k2] if x is not None else None) for k, k2 in (("n", "n"), ("wins", "wins"), ("miss", "avg_miss"), ("miss_simple", "avg_miss_simple"))},
                      **{f"hold_{k}": (h[k2] if h is not None else None) for k, k2 in (("n", "n"), ("wins", "wins"), ("miss", "avg_miss"), ("miss_simple", "avg_miss_simple"), ("wins_v_solo", "wins_v_solo"), ("miss_solo", "miss_solo"))},
                      "ratio_move_pct": s0.ratio_move_median_pct.get(g, np.nan), "lead_days": lead.lead_days_median.get(g, np.nan),
                      "verdict": verdict(a, x, h) if dh.SHOW_HOLDOUT else "(holdout hidden)",
                      "verdict_v_solo": verdict(v_solo(a), v_solo(x), v_solo(h)) if dh.SHOW_HOLDOUT and which != "solo" else ""})
        if dh.SHOW_HOLDOUT:
            print(f"\n[{which}] {name}: companies expected to clear all three win-count bars if every quarter were a coin toss: {chance:.3f}")
    V = pd.DataFrame(V)
    V.to_csv(HERE / "verdicts.csv", index=False)
    print("\n=== Verdicts ===")
    print(V.drop(columns=["forecaster", "name"], errors="ignore").to_string(index=False))
    out = m[["company", "period_end", "release_date", "growth", "scope", "ratio", "y"]].copy()
    out["simple"] = naive
    out["solo"] = solo_f
    for k, v in named.items():
        out["named_" + k] = F[v]
    out[per.isin(all_p if dh.SHOW_HOLDOUT else pre)].round(2).to_csv(HERE / "forecasts.csv", index=False)


if __name__ == "__main__":
    main()
