"""Pooled deep test, six Macau casino operators: can anything forecast the SHARE MOVEMENT that
the solo signal (market total times last quarter's share) cannot see?

Run:  .venv/Scripts/python -I studies/f_macau/analyse.py --no-holdout   (holdout hidden)
      .venv/Scripts/python -I studies/f_macau/analyse.py                (scores the holdout once)

Reads panel.csv and features.csv. Figure: year-on-year growth of each operator's Macau revenue (%).
Every model forecasts dshare (the change in log share of market GGR since last quarter); the
forecast of growth is (1 + solo growth) * exp(dshare forecast) - 1. dshare = 0 is the solo signal.

Fixed before any results (see deep_results.md):
  simple forecasts   same growth as last quarter / same as a year ago; the harder one is chosen
                     on tested quarters before the holdout
  no-fit forecasters solo; peer = (market - rivals already reported) split by last quarter's shares
  Stage 2            split (VIP mix x operator, ridge), own history, Wikipedia, border gates, peer (least squares)
  Stage 3            ridge, lasso, tree, forest, boosting, average; once without and once with rivals' reports
  views              all tested quarters; outside 2020-2023 with models refitted without those years
  holdout            last eight calendar quarters; one full-lead and one peer forecaster named before it
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh  # noqa: E402

pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
NAMES = {"sands": "Sands China", "galaxy": "Galaxy Entertainment", "melco": "Melco Resorts (Macau)",
         "wynn": "Wynn Macau", "mgm": "MGM China", "sjm": "SJM Holdings"}
COMP = list(NAMES)
OWN = ["lag1", "lag4", "own_open", "rival_open"]
SPLIT = ["vip_" + c for c in COMP]
WIKI = ["dwiki_en", "dwiki_zh"]
GATES = ["cotai_signed", "overnight_signed"]
PEER = ["peer_adj", "peer_mean", "n_peers"]
EXPECT_POSITIVE = WIKI + GATES            # alternative inputs and the sign they should have
FIRST_TEST = "2019-03-31"                 # 16 earlier quarters exist for the machine-learning models


def to_growth(solo, yhat):
    return ((1 + solo / 100) * np.exp(np.clip(yhat, -1, 1)) - 1) * 100


def main():
    f = pd.read_csv(HERE / "features.csv", parse_dates=["period_end", "release_date", "asof", "peer_last_release", "dsec_public", "vip_public"])
    f["scope"] = f.scope.fillna("")
    H = {h: g.sort_values(["period_end", "company"]).reset_index(drop=True) for h, g in f.groupby("h")}
    m = H[3]
    per = m.period_end.dt.strftime("%Y-%m-%d")
    comp = m.company
    actual = m.growth.where(~m.scope.str.contains("exclude"))
    y = m.y
    solo = m.solo
    zero = pd.Series(0.0, index=m.index)
    for c in COMP:
        for h in H:
            H[h]["co_" + c] = (H[h].company == c).astype(float)
    CO = ["co_" + c for c in COMP]

    def X(h, cols):
        return H[h][cols].fillna(0.0)

    # ------------------------------------------------ tested quarters, holdout, simple forecasts
    test_all = sorted(p for p in per.unique() if p >= FIRST_TEST)
    pre, hold = dh.split_holdout(test_all)
    in_pre, in_hold = per.isin(pre), per.isin(hold)
    last_g = m.groupby("company").growth.shift(1)          # last quarter's growth, already released
    nname, naive, nmiss = dh.harder_naive(actual, {"same growth as last quarter": last_g, "same as a year ago": zero},
                                          in_pre & actual.notna() & last_g.notna() & solo.notna())
    print(f"Panel: {len(m)} company-quarters {per.min()} to {per.max()}; with a usable figure: {int(actual.notna().sum())}")
    print(f"Tested quarters: {test_all[0]} to {test_all[-1]} ({len(test_all)}); holdout {hold[0]} to {hold[-1]}")
    print("Stage 1, simple forecasts on tested quarters before the holdout (average miss, points):",
          {k: round(v, 1) for k, v in nmiss.items()}, "->", nname)
    nc = dh.not_covid(per)
    print("  the same outside 2020-23:", {k: round(float((v - actual)[in_pre & nc & actual.notna() & solo.notna()].abs().mean()), 2)
                                           for k, v in {"last quarter": last_g, "year ago": zero}.items()})

    # ------------------------------------------------ does each input see the share movement? (before the holdout)
    early = per < hold[0]
    chk = []
    P1 = H[1]
    for name, s, kind in ([(c, m[c], "alternative, company level") for c in WIKI] +
                          [("cotai_signed", m.cotai_signed, "alternative, place level"), ("overnight_signed", m.overnight_signed, "alternative, place level")] +
                          [("vip_gap (per company)", m.vip_gap, "market split"), ("lag1", m.lag1, "own history"), ("lag4", m.lag4, "own history"),
                           ("own_open", m.own_open, "own disclosure"), ("rival_open", m.rival_open, "rivals' disclosure"),
                           ("peer_adj", P1.peer_adj, "rivals' reports"), ("peer_mean", P1.peer_mean, "rivals' reports")]):
        row = {"input": name, "kind": kind}
        for tag, mask in (("all", early), ("ex2020_23", early & nc)):
            ok = mask & s.notna() & y.notna()
            row["n_" + tag] = int(ok.sum())
            row["pooled_" + tag] = round(float(np.corrcoef(s[ok], y[ok])[0, 1]), 2) if ok.sum() > 10 and s[ok].std() > 0 else np.nan
            pc = [np.corrcoef(s[ok & (comp == c)], y[ok & (comp == c)])[0, 1] for c in COMP
                  if (ok & (comp == c)).sum() >= 8 and s[ok & (comp == c)].std() > 0]
            row["median_company_" + tag] = round(float(np.median(pc)), 2) if pc else np.nan
        chk.append(row)
    # sector inputs against the market total (changes against changes)
    sec = pd.read_csv(HERE / "sector_quarterly.csv", parse_dates=["period_end"]).set_index("period_end")
    sec = sec[sec.index < hold[0]]
    dm = np.log(sec.mkt_mop).diff()
    for name in ("arr_total", "arr_mainland", "arr_overnight", "hotel_occupancy", "hk_hzmb", "hk_macau_ferry"):
        ds = np.log(sec[name].where(sec[name] > 0)).diff()
        row = {"input": name + " (v market GGR)", "kind": "sector level"}
        for tag, mask in (("all", sec.index >= "2014-01-01"), ("ex2020_23", ~sec.index.year.isin([2020, 2021, 2022, 2023]) & (sec.index >= "2014-01-01"))):
            ok = mask & ds.notna() & dm.notna()
            row["n_" + tag] = int(ok.sum())
            row["pooled_" + tag] = round(float(np.corrcoef(ds[ok], dm[ok])[0, 1]), 2) if ok.sum() >= 6 else np.nan
        chk.append(row)
    chk = pd.DataFrame(chk)
    chk["kept"] = ""
    for c in EXPECT_POSITIVE:
        r = chk.input == c
        chk.loc[r, "kept"] = np.where(chk.loc[r, "pooled_ex2020_23"] >= 0.05, "yes", "no: sees nothing")
    chk.to_csv(HERE / "alt_checks.csv", index=False)
    print("\n=== Does each input see the share movement? (correlation with dshare, quarters before the holdout) ===")
    print(chk.to_string(index=False))
    alt_kept = [c for c in EXPECT_POSITIVE if (chk.loc[chk.input == c, "kept"] == "yes").all()]
    print("alternative inputs kept for Stage 3:", alt_kept or "none")
    wiki_kept, gates_kept = [c for c in WIKI if c in alt_kept], [c for c in GATES if c in alt_kept]

    # ------------------------------------------------ forecasters
    FULL = OWN + SPLIT + alt_kept + CO
    lin, tree = dh.linear_models(), dh.tree_models()
    specs = {  # name: (lead class, horizon frame, inputs, model factory, min training quarters)
        "split: VIP mix by operator (ridge)": ("full", 3, SPLIT, lin["ridge"], 12),
        "own history and openings (least squares)": ("full", 3, OWN, dh.ols, 12),
        "Wikipedia views share (least squares)": ("full", 3, WIKI, dh.ols, 12),
        "border gates and overnight visitors (least squares)": ("full", 3, GATES, dh.ols, 12),
        "rivals' reports, fitted (least squares)": ("peer", 1, ["peer_adj", "peer_mean"], dh.ols, 12),
    }
    for k, mk in {**lin, **tree}.items():
        specs[f"all inputs, no rivals: {k}"] = ("full", 3, FULL, mk, 16)
        specs[f"all inputs, with rivals: {k}"] = ("peer", 1, FULL + PEER, mk, 16)
    lead_class = {"solo: market x last share (no-fit)": "full", "peer: market left after rivals reported (no-fit)": "peer"}
    yh, yh_ex, imp = {}, {}, {}
    yh["solo: market x last share (no-fit)"] = zero.copy()
    yh["peer: market left after rivals reported (no-fit)"] = H[1].peer_adj.fillna(0.0)
    for k in list(yh):
        yh_ex[k] = yh[k]
    for name, (cls, h, cols, mk, mtp) in specs.items():
        lead_class[name] = cls
        imp[name] = []
        yh[name] = dh.walk_forward(y, X(h, cols), zero, per, test_all, mk, min_train_periods=mtp, fallback=zero, keep_importance=imp[name])
        yh_ex[name] = dh.walk_forward(y, X(h, cols), zero, per, [p for p in test_all if p[:4] not in dh.COVID], mk,
                                      train_mask=nc, min_train_periods=mtp, fallback=zero)
    for cls, tag in (("full", "no rivals"), ("peer", "with rivals")):
        # average of the best linear and the best tree model, chosen on quarters before the holdout
        def pre_miss(n):
            g = to_growth(solo, yh[n])
            return float((g - actual)[in_pre & actual.notna() & g.notna()].abs().mean())
        bl = min([f"all inputs, {tag}: {k}" for k in lin], key=pre_miss)
        bt = min([f"all inputs, {tag}: {k}" for k in tree], key=pre_miss)
        nm = f"all inputs, {tag}: average of {bl.split(': ')[1]} and {bt.split(': ')[1]}"
        yh[nm], yh_ex[nm] = (yh[bl] + yh[bt]) / 2, (yh_ex[bl] + yh_ex[bt]) / 2
        lead_class[nm] = cls
    F = {k: to_growth(solo, v) for k, v in yh.items()}
    F_ex = {k: to_growth(solo, v) for k, v in yh_ex.items()}
    F["simple: " + nname] = naive
    F_ex["simple: " + nname] = naive
    solo_f = F["solo: market x last share (no-fit)"]

    # ------------------------------------------------ scoring
    tested = per.isin(test_all) & actual.notna() & solo.notna() & naive.notna()
    eras = {"before holdout": tested & in_pre, "before holdout, outside 2020-23 (refit)": tested & in_pre & nc,
            "2019": tested & (per.str[:4] == "2019"), "2020-2023": tested & ~nc, "2024 before holdout": tested & in_pre & (per.str[:4] == "2024")}
    if dh.SHOW_HOLDOUT:
        eras.update({"all tested": tested, "outside 2020-23 (refit)": tested & nc, "holdout": tested & in_hold})
    eras["2015-2018 (no-fit only)"] = (per < FIRST_TEST) & actual.notna() & solo.notna() & naive.notna()
    rows = []
    for name in F:
        for era, em in eras.items():
            src = F_ex if "refit" in era else F
            for g, gm in [("ALL", pd.Series(True, index=m.index))] + [(c, comp == c) for c in COMP]:
                a = dh.score(src[name], actual, naive, em & gm)
                b = dh.score(src[name], actual, solo_f, em & gm)
                if a:
                    rows.append({"forecaster": name, "lead": lead_class.get(name, "simple"), "era": era, "group": g, **a,
                                 "wins_v_solo": b["wins"], "miss_solo": b["avg_miss_simple"], "direction_v_solo": b["direction"],
                                 "big_wins_v_solo": b["big_wins"], "big_n_v_solo": b["big_n"],
                                 "median_miss": round(float((src[name] - actual)[em & gm].abs().median()), 2),
                                 "median_miss_simple": round(float((naive - actual)[em & gm].abs().median()), 2)})
    S = pd.DataFrame(rows)

    def cell(name, era, g="ALL"):
        r = S[(S.forecaster == name) & (S.era == era) & (S.group == g)]
        return None if r.empty else r.iloc[0]

    def table(era_list, g="ALL"):
        out = pd.DataFrame(index=list(F), columns=era_list, dtype=object)
        for n in F:
            for e in era_list:
                r = cell(n, e, g)
                out.loc[n, e] = "" if r is None else f"{r.wins}/{r.n} {r.avg_miss:.1f} | v solo {r.wins_v_solo}/{r.n} ({r.miss_solo:.1f}) d{r.direction:.2f}"
        return out
    print("\n=== All operators. Each cell: wins v simple / rows, average miss | wins v solo (solo's miss), direction v simple ===")
    print(table(["before holdout", "before holdout, outside 2020-23 (refit)", "2015-2018 (no-fit only)"]).to_string())

    # ------------------------------------------------ name one forecaster per lead class (before the holdout)
    rank = pd.DataFrame({"lead": pd.Series(lead_class)})
    rank["miss_all"] = [cell(n, "before holdout").avg_miss for n in rank.index]
    rank["miss_ex"] = [cell(n, "before holdout, outside 2020-23 (refit)").avg_miss for n in rank.index]
    named = {}
    for cls in ("full", "peer"):
        r = rank[(rank.lead == cls) | ((cls == "peer") & (rank.index == "solo: market x last share (no-fit)"))].copy()
        r["rank"] = (r.miss_all.rank() + r.miss_ex.rank()) / 2
        rank.loc[r.index, "avg_rank_" + cls] = r["rank"]
        named[cls] = r["rank"].idxmin()
    print("\n=== Ranking before the holdout (average of the rank on both views; lower is better) ===")
    print(rank.sort_values(["lead", "miss_ex"]).round(2).to_string())
    if named["peer"].startswith("solo"):
        named["peer"] = rank[rank.lead == "peer"].assign(r=lambda d: d.avg_rank_peer).r.idxmin()
        print("  (the solo signal ranked first even among the peer candidates; the best true peer forecaster is named instead)")
    dh.frozen_choices(
        target="year-on-year growth of each operator's Macau revenue; models fit the share movement (dshare)",
        harder_simple_forecast=nname,
        full_lead_forecaster=named["full"], peer_forecaster=named["peer"],
        inputs_full=", ".join(OWN + ["VIP mix x operator"] + alt_kept + ["operator"]),
        inputs_peer="the same plus peer_adj, peer_mean, n_peers (rivals released at least one day earlier)",
        models="ridge/lasso (shrinkage searched inside each training window), tree depth 2, forest 200x3, boosting 50x2 at 0.05",
        tested=f"{test_all[0]} to {test_all[-1]}", holdout=f"{hold[0]} to {hold[-1]}",
        scope="quarters marked exclude in scope_changes.csv are never trained on or scored",
        versions=f"{len(F) - 1} forecasters, each also refitted without 2020-2023")

    if dh.SHOW_HOLDOUT:
        print("\n=== Holdout run ===")
        print(table(["all tested", "outside 2020-23 (refit)", "holdout"]).to_string())
        print("\nBy era:")
        print(table(["2019", "2020-2023", "2024 before holdout", "holdout"]).loc[["simple: " + nname, "solo: market x last share (no-fit)", named["full"], named["peer"]]].to_string())
        print("\nBig moves (top third by distance of the actual from the simple forecast):")
        for n in dict.fromkeys(["solo: market x last share (no-fit)", named["full"], named["peer"]]):
            for e in ("all tested", "outside 2020-23 (refit)", "holdout"):
                r = cell(n, e)
                print(f"  {n[:50]:50s} {e:26s} v simple {r.big_wins}/{r.big_n}, miss {r.big_miss} v {r.big_miss_simple}, direction {r.big_direction}; v solo {r.big_wins_v_solo}/{r.big_n_v_solo}")
        print("\nMedian miss (holdout):", {n[:30]: (cell(n, "holdout").median_miss) for n in F})
    S["named"] = S.forecaster.map({v: k for k, v in named.items()}).fillna("")
    S.to_csv(HERE / "summary.csv", index=False)

    # ------------------------------------------------ lead in days and timeline
    lead_solo = (m.release_date - (m.period_end + pd.Timedelta(days=1))).dt.days
    p1 = H[1]
    lead_peer = (p1.release_date - p1.peer_last_release).dt.days
    last_alt = pd.concat([m.dsec_public, m.vip_public], axis=1).max(axis=1)
    lead_tab = pd.DataFrame({"solo_lead_days": lead_solo.groupby(comp).median(),
                             "days_from_last_alt_input": (m.release_date - last_alt).dt.days.groupby(comp).median(),
                             "quarters_with_a_rival_first": (p1.n_peers > 0).groupby(comp).mean().round(2),
                             "rivals_first_avg": p1.n_peers.groupby(comp).mean().round(1),
                             "peer_lead_days_median": lead_peer.groupby(comp).median(),
                             "peer_lead_days_min": lead_peer.groupby(comp).min()})
    print("\n=== Lead in days before the operator's own release (median) ===")
    print(lead_tab.to_string())
    tl = []
    for which, name in named.items():
        for h in (60, 30, 14, 3, 1):
            if name in specs:
                cls, h0, cols, mk, mtp = specs[name]
                yy = dh.walk_forward(y, X(h0, cols), zero, per, test_all, mk, min_train_periods=mtp, fallback=zero, X_pred=X(h, cols))
            elif name.startswith("peer"):
                yy = H[h].peer_adj.fillna(0.0)
            elif name.startswith("solo"):
                yy = zero
            else:   # the average of two models
                parts = []
                tag = "no rivals" if which == "full" else "with rivals"
                for k in name.split("average of ")[1].split(" and "):
                    cls, h0, cols, mk, mtp = specs[f"all inputs, {tag}: {k}"]
                    parts.append(dh.walk_forward(y, X(h0, cols), zero, per, test_all, mk, min_train_periods=mtp, fallback=zero, X_pred=X(h, cols)))
                yy = (parts[0] + parts[1]) / 2
            g = to_growth(H[h].solo, yy)
            for era, em in (("before holdout", tested & in_pre), ("before holdout, outside 2020-23", tested & in_pre & nc)) + \
                    ((("all tested", tested), ("outside 2020-23", tested & nc), ("holdout", tested & in_hold)) if dh.SHOW_HOLDOUT else ()):
                a = dh.score(g, actual, naive, em)
                b = dh.score(g, actual, solo_f, em)
                tl.append({"named": which, "forecaster": name, "days_before": h, "era": era, "n": a["n"], "wins": a["wins"],
                           "avg_miss": a["avg_miss"], "avg_miss_simple": a["avg_miss_simple"], "wins_v_final_solo": b["wins"]})
    tl = pd.DataFrame(tl)
    tl.to_csv(HERE / "timeline.csv", index=False)
    print("\n=== Timeline: the named forecasts as they stood N days before each release (average miss) ===")
    print(tl.pivot_table(index=["named", "days_before"], columns="era", values="avg_miss").sort_index(ascending=[True, False]).to_string())

    # ------------------------------------------------ importance
    ir = []
    for name in named.values():
        for n2 in ([name] if name in imp else [f"all inputs, {'no rivals' if lead_class[name] == 'full' else 'with rivals'}: {k}"
                                                   for k in name.split("average of ")[-1].split(" and ")] if "average" in name else []):
            lst = [v for t, v in imp[n2] if (dh.SHOW_HOLDOUT or t in pre) and v]
            if lst:
                avg = pd.DataFrame(lst).mean().sort_values(ascending=False)
                for k, v in avg.items():
                    ir.append({"model": n2, "input": k, "share_of_weight": round(float(v), 3)})
    ir = pd.DataFrame(ir)
    ir.to_csv(HERE / "importance.csv", index=False)
    if len(ir):
        print("\n=== What the named models used (average share of weight) ===")
        print(ir.groupby("model").head(8).to_string(index=False))

    # ------------------------------------------------ verdicts
    def verdict(a, x, h):
        if a is None:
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
        """Re-express a score row with the solo signal as the forecast to beat."""
        if r is None:
            return None
        return pd.Series({"n": r.n, "wins": r.wins_v_solo, "win_share": r.wins_v_solo / r.n, "avg_miss": r.avg_miss, "avg_miss_simple": r.miss_solo})
    V = []
    rng = np.random.default_rng(0)
    for which, name in list(named.items()) + [("solo", "solo: market x last share (no-fit)")]:
        chance = 0.0
        for g in ["ALL"] + COMP:
            a, x, h = cell(name, "all tested", g), cell(name, "outside 2020-23 (refit)", g), cell(name, "holdout", g)
            b = cell(name, "before holdout", g)
            if dh.SHOW_HOLDOUT and g != "ALL" and a is not None:
                gm = tested & (comp == g)
                flips = rng.random((20000, int(gm.sum()))) < 0.5
                ex_i, ho_i = nc[gm].values, in_hold[gm].values
                clear = (flips.mean(axis=1) >= 0.7) & (flips[:, ex_i].mean(axis=1) >= 0.7) & (flips[:, ho_i].sum(axis=1) >= 0.625 * ho_i.sum())
                chance += clear.mean()
            src = a if dh.SHOW_HOLDOUT else b
            if src is None:
                continue
            V.append({"named": which, "forecaster": name, "company": g, "name": NAMES.get(g, "All six operators"),
                      "tested": src.n, "wins": src.wins, "miss": src.avg_miss, "miss_simple": src.avg_miss_simple,
                      "wins_v_solo": src.wins_v_solo, "miss_solo": src.miss_solo, "direction": src.direction,
                      "ex_n": x.n if x is not None else None, "ex_wins": x.wins if x is not None else None,
                      "ex_miss": x.avg_miss if x is not None else None, "ex_miss_simple": x.avg_miss_simple if x is not None else None,
                      "ex_wins_v_solo": x.wins_v_solo if x is not None else None, "ex_miss_solo": x.miss_solo if x is not None else None,
                      "hold_n": h.n if h is not None else None, "hold_wins": h.wins if h is not None else None,
                      "hold_miss": h.avg_miss if h is not None else None, "hold_miss_simple": h.avg_miss_simple if h is not None else None,
                      "hold_wins_v_solo": h.wins_v_solo if h is not None else None, "hold_miss_solo": h.miss_solo if h is not None else None,
                      "verdict": verdict(a, x, h) if dh.SHOW_HOLDOUT else "(holdout hidden)",
                      # the same rule with the solo signal as the forecast to beat (column added after the holdout run)
                      "verdict_v_solo": verdict(v_solo(a), v_solo(x), v_solo(h)) if dh.SHOW_HOLDOUT and which != "solo" else ""})
        if dh.SHOW_HOLDOUT:
            print(f"\n[{which}] {name}: companies expected to clear all three win-count bars if every quarter were a coin toss: {chance:.3f}")
    V = pd.DataFrame(V)
    V.to_csv(HERE / "verdicts.csv", index=False)
    if dh.SHOW_HOLDOUT:
        print("\nNot named (for information): the no-fit peer forecaster by company, holdout and outside 2020-23")
        print(S[(S.forecaster.str.startswith("peer:")) & S.era.isin(["holdout", "outside 2020-23 (refit)", "all tested"])]
              [["era", "group", "n", "wins", "avg_miss", "avg_miss_simple", "wins_v_solo", "miss_solo", "median_miss"]].to_string(index=False))
    print("\n=== Verdicts (v the simple forecast; v solo alongside) ===")
    print(V.drop(columns=["forecaster", "name"]).to_string(index=False))
    out = m[["company", "period_end", "release_date", "growth", "scope"]].copy()
    out["simple"] = naive
    for k, v in F.items():
        if k in list(named.values()) or k.startswith("solo") or k.startswith("peer"):
            out[k.split(":")[0] if k.startswith(("solo", "peer")) else "named_" + lead_class[k]] = v
    out[per.isin(test_all if dh.SHOW_HOLDOUT else pre) | (per < FIRST_TEST)].round(2).to_csv(HERE / "forecasts.csv", index=False)


if __name__ == "__main__":
    main()
