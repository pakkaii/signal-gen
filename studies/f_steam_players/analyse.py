"""Deep test, family "Steam player counts" (studies/f_steam_players).

Question: do free counts of people playing a company's games on Steam (steamcharts.com),
with Wikipedia page views and exchange rates, forecast the revenue figure the company
reports, before it reports?

Run:  .venv/Scripts/python -I studies/f_steam_players/analyse.py --no-holdout   (holdout hidden;
          also writes frozen_choices.json: the named forecasters)
      .venv/Scripts/python -I studies/f_steam_players/analyse.py                (scores the holdout once)

All misses are in percent of the reported figure, so companies can be compared and pooled.
A "win" = closer to the reported figure than the HARDEST simple forecast on the same rows
(the simple forecast with the smallest average miss on exactly the rows being scored).

Simple forecasts (all five are scored):
  level       same as last quarter
  growth      same year-on-year growth as last quarter
  year_ago    same as the same quarter a year ago
  avg4        average of the last four quarters
  calendar    release-aware: last quarter times the typical past step for quarters with the
              same launch pattern (a new game this quarter / last quarter), learned from
              earlier quarters only; needs three earlier examples, else level

No-fit forecasters (no training): signal S is avg (average concurrent players, summed over
the company's games, averaged over the quarter's months) or peak (monthly peaks).
  nf_<S>_q    last quarter's figure x S this quarter / S last quarter
  nf_<S>_y    year-ago figure x S this quarter / S a year ago
  nf_<S>_s    S this quarter x average figure-per-player of the last four quarters
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import deep_helpers as dh  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
SHOW = dh.SHOW_HOLDOUT
SIMPLES = ["level", "growth", "year_ago", "avg4", "calendar"]
NOFIT = ["nf_%s_%s" % (s, k) for s in ("avg", "peak") for k in ("q", "y", "s")]
STEAM_IN = ["d_avg", "d_peak", "d_surge"]                 # inputs that come from Steam
OTHER_IN = ["d_wiki", "d_fx", "rev", "lag_dy", "launch", "launch_prev"]
SEES_BAR = 0.30        # fixed beforehand: change-on-change correlation an input needs to "see the company"
MARGIN = 0.05          # a fitted challenger must beat the no-fit forecaster by 5% of the miss on both views
NAMES = {"paradox": "Paradox Interactive", "11bit": "11 bit studios", "cdprojekt": "CD Projekt",
         "pearlabyss": "Pearl Abyss", "krafton": "Krafton", "ubisoft": "Ubisoft"}


# ------------------------------------------------------------------ build the working table
def load():
    p = pd.read_csv(HERE / "panel.csv", dtype={"release_date": str, "period_end": str})
    out = []
    for (c, f), g in p.groupby(["company", "figure"], sort=False):
        g = g.set_index("period_end").sort_index()
        grid = pd.period_range(g.index[0][:7], g.index[-1][:7], freq="Q").strftime("%Y-%m")
        full = [x for x in pd.date_range(g.index[0], g.index[-1], freq="QE").strftime("%Y-%m-%d")]
        g = g.reindex(full)
        g["company"], g["figure"], g["role"] = c, f, g["role"].dropna().iloc[0]
        y = g["reported"].where(g["scope_change"].fillna("") == "")
        g["y"] = g["reported"]
        y1, y4 = g["reported"].shift(1), g["reported"].shift(4)
        g["level"] = y1
        g["growth"] = y4 * y1 / g["reported"].shift(5)
        g["year_ago"] = y4
        g["avg4"] = sum(g["reported"].shift(k) for k in (1, 2, 3, 4)) / 4
        # release-aware simple forecast, learned from earlier quarters only
        la = g["launch"].fillna(0).astype(int)
        step = g["reported"] / y1
        cal = []
        for i in range(len(g)):
            st = (la.iloc[i], la.iloc[i - 1] if i else 0)
            past = [step.iloc[j] for j in range(1, i)
                    if (la.iloc[j], la.iloc[j - 1]) == st and np.isfinite(step.iloc[j])]
            cal.append(y1.iloc[i] * (np.median(past) if len(past) >= 3 else 1.0))
        g["calendar"] = cal
        for s in ("avg", "peak"):
            for tag in ("", "_2m", "_1m"):
                S = g[s + tag]
                g["nf_%s_q%s" % (s, tag)] = y1 * S / S.shift(1)
                g["nf_%s_y%s" % (s, tag)] = y4 * S / S.shift(4)
                ratio = g["reported"] / S
                g["nf_%s_s%s" % (s, tag)] = S * sum(ratio.shift(k) for k in (1, 2, 3, 4)) / 4
        # inputs for fitted models: changes on the previous quarter, in logs
        g["dy"] = np.log(g["reported"] / y1)
        g["base"] = np.log(y1)
        for tag in ("", "_2m"):
            g["d_avg" + tag] = np.log(g["avg" + tag] / g["avg" + tag].shift(1))
            g["d_peak" + tag] = np.log(g["peak" + tag] / g["peak" + tag].shift(1))
            sh = g["surge" + tag] / g["avg" + tag]
            g["d_surge" + tag] = sh - sh.shift(1)
        g["d_wiki"] = np.log(g["wiki"] / g["wiki"].shift(1))
        g["d_fx"] = np.log(g["fx"] / g["fx"].shift(1))
        g["rev"] = np.log(y1 / g["avg4"])
        g["lag_dy"] = g["dy"].shift(1)
        g["launch"] = la
        g["launch_prev"] = la.shift(1).fillna(0).astype(int)
        g["dy_yoy"] = np.log(g["reported"] / y4)
        for s in ("avg", "peak", "wiki"):
            g["d_%s_yoy" % s] = np.log(g[s] / g[s].shift(4))
        g["scope_bad"] = g["scope_change"].fillna("") != ""
        rep = g.index[g["reported"].notna()]
        g["holdout"] = g.index.isin(rep[-8:])
        g = g.replace([np.inf, -np.inf], np.nan)
        out.append(g.reset_index().rename(columns={"index": "period_end"}))
    D = pd.concat(out, ignore_index=True)
    D["key"] = D["company"] + "|" + D["figure"]
    return D


def pct_miss(f, a):
    return (f - a).abs() / a * 100


def score_rows(D, fnames, rows):
    """Like for like: only rows where every forecaster in fnames and every simple forecast
    exists. Returns (list of result dicts, simple-miss dict)."""
    need = fnames + SIMPLES
    r = rows & D["y"].notna() & D[need].notna().all(axis=1) & ~D["scope_bad"]
    n = int(r.sum())
    if n == 0:
        return [], {}
    a = D.loc[r, "y"]
    sm = {s: float(pct_miss(D.loc[r, s], a).mean()) for s in SIMPLES}
    hard = min(sm, key=sm.get)
    eh = pct_miss(D.loc[r, hard], a)
    move = a - D.loc[r, hard]
    big = move.abs() / a >= (move.abs() / a).quantile(2 / 3)
    res = []
    for fn in fnames:
        e = pct_miss(D.loc[r, fn], a)
        right = np.sign(D.loc[r, fn] - D.loc[r, hard]) == np.sign(move)
        res.append({"forecaster": fn, "n": n, "wins": int((e < eh).sum()),
                    "win_share": round(float((e < eh).mean()), 2), "miss": round(float(e.mean()), 1),
                    "hardest_simple": hard, "miss_simple": round(sm[hard], 1),
                    "direction": round(float(right.mean()), 2), "big_n": int(big.sum()),
                    "big_wins": int((e < eh)[big].sum()), "median_miss": round(float(e.median()), 1)})
    return res, {k: round(v, 1) for k, v in sm.items()}


def eras(D):
    yr = D["period_end"].str[:4]
    e = {"all": pd.Series(True, index=D.index),
         "ex2020_23": dh.not_covid(D["period_end"]),
         "2024on": yr >= "2024",
         "pre_holdout": ~D["holdout"]}
    if SHOW:
        e["holdout"] = D["holdout"]
    else:                                   # holdout hidden: every era excludes it
        e = {k: v & ~D["holdout"] for k, v in e.items()}
    return e


def table(D, key, fnames, set_name, extra_mask=None):
    rows = []
    simple_rows = []
    for era, em in eras(D).items():
        m = (D["key"] == key) & em
        if extra_mask is not None:
            m = m & extra_mask
        res, sm = score_rows(D, fnames, m)
        for x in res:
            rows.append({"key": key, "set": set_name, "era": era, **x})
        if sm:
            simple_rows.append({"key": key, "set": set_name, "era": era, "n": res[0]["n"], **sm})
    return rows, simple_rows


def cell(df, fn, era):
    x = df[(df.forecaster == fn) & (df.era == era)]
    if not len(x):
        return "-"
    x = x.iloc[0]
    return "%d/%d %.1f v %.1f" % (x.wins, x.n, x.miss, x.miss_simple)


def show(df, fnames, title):
    er = list(dict.fromkeys(df.era))
    t = pd.DataFrame({e: [cell(df, f, e) for f in fnames] for e in er}, index=fnames)
    print("\n" + title + "   [cell: wins/periods, average miss % v hardest simple's miss %]")
    print(t.to_string())


# ------------------------------------------------------------------ main
def main():
    D = load()
    keys = list(dict.fromkeys(D["key"]))
    primary = [k for k in keys if D.loc[D.key == k, "role"].iloc[0] == "primary"]
    print("Holdout shown:", SHOW, "| figures:", len(keys), "| primary:", len(primary))
    E = eras(D)
    allsum, allsimple = [], []

    # ---------- Stage 0/1: does each signal see the company? (pre-holdout rows only)
    print("\n=== Does the signal see the company? Correlation of quarter-on-quarter changes (and"
          " year-on-year), periods before the holdout ===")
    sees = []
    for k in keys:
        g = D[(D.key == k) & ~D.holdout & ~D.scope_bad]
        row = {"key": k, "n": int(g[["dy", "d_avg"]].dropna().shape[0])}
        for inp in STEAM_IN + ["d_wiki"]:
            x = g[["dy", inp]].dropna()
            row[inp] = round(float(x.corr().iloc[0, 1]), 2) if len(x) >= 8 else np.nan
        for s in ("avg", "peak", "wiki"):
            x = g[["dy_yoy", "d_%s_yoy" % s]].dropna()
            row["yoy_" + s] = round(float(x.corr().iloc[0, 1]), 2) if len(x) >= 8 else np.nan
        # steadiness of revenue per player against the size of the growth being forecast
        ratio = (g["y"] / g["avg"]).dropna()
        row["ratio_move_pct"] = round(float((np.log(ratio).diff().abs().median()) * 100), 1) if len(ratio) > 4 else np.nan
        row["figure_move_pct"] = round(float(g["dy"].abs().median() * 100), 1)
        sees.append(row)
    sees = pd.DataFrame(sees).set_index("key")
    print(sees.to_string())
    print("ratio_move_pct = typical quarterly change in revenue per average player; "
          "figure_move_pct = typical quarterly change in the figure itself.")
    sees.to_csv(HERE / "sees_company.csv")
    # an input that fails the bar is dropped (set to 'no change') for that company in every model
    for k in keys:
        for inp in STEAM_IN + ["d_wiki"]:
            c = sees.loc[k, inp]
            if not (c >= SEES_BAR):
                D.loc[D.key == k, inp] = D.loc[D.key == k, inp] * 0.0       # stays missing where missing
                if inp + "_2m" in D:
                    D.loc[D.key == k, inp + "_2m"] = D.loc[D.key == k, inp + "_2m"] * 0.0
    failed = {k: [i for i in STEAM_IN + ["d_wiki"] if not (sees.loc[k, i] >= SEES_BAR)] for k in keys}
    print("Inputs dropped for failing the %.2f bar:" % SEES_BAR, json.dumps(failed, indent=1))

    # ---------- Stage 1: no-fit forecasters against all simple forecasts (set A)
    print("\n=== Set A: no-fit forecasters, every quarter where all of them and all simple forecasts exist ===")
    for k in keys:
        rows, srows = table(D, k, NOFIT, "A")
        allsum += rows
        allsimple += srows
        if rows:
            df = pd.DataFrame(rows)
            show(df, NOFIT, k)
    S = pd.DataFrame(allsimple)
    print("\nAverage miss % of each simple forecast (set A):")
    print(S.to_string(index=False))

    # ---------- Stage 2: fitted combinations (least squares on up to two inputs), walk-forward
    COMBOS = {
        "c_players": ["d_avg"],
        "c_peak": ["d_peak"],
        "c_players_surge": ["d_avg", "d_surge"],
        "c_players_wiki": ["d_avg", "d_wiki"],
        "c_players_fx": ["d_avg", "d_fx"],
        "c_players_rev": ["d_avg", "rev"],
        "c_players_2m": ["d_avg_2m"],
        # the same models without the Steam data
        "w_drift": [],
        "w_wiki": ["d_wiki"],
        "w_fx": ["d_fx"],
        "w_rev": ["rev"],
    }
    # level models: the figure itself on players and surge (both times the exchange rate, since
    # players pay mostly in US dollars and the company reports in its own currency)
    LEVELS = {
        "l_players": ["avg_fx"],
        "l_players_surge": ["avg_fx", "surge_fx"],
        "l_players_surge_2m": ["avg_2m_fx", "surge_2m_fx"],
        "l_launch_only": ["launch", "launch_prev"],       # knows a launch happened, not how big: no player data
    }
    for c in ("avg", "surge", "avg_2m", "surge_2m"):
        D[c + "_fx"] = D[c] * D["fx"]
    D["zero"] = 0.0
    D["const"] = 0.0
    for k in keys:
        g = D[D.key == k]
        if g["role"].iloc[0] != "primary" and k != "paradox|revenue_pc":
            continue
        tp = sorted(g.loc[g.y.notna() & (SHOW | ~g.holdout), "period_end"])
        for name, cols in COMBOS.items():
            X = g[cols] if cols else g[["const"]]
            ok_train = ~g["scope_bad"]
            f = dh.walk_forward(g["dy"], X, g["base"], g["period_end"], tp, dh.ols,
                                train_mask=ok_train, min_train_periods=12)
            D.loc[g.index, name] = np.exp(f)
            fx_ = dh.walk_forward(g["dy"], X, g["base"], g["period_end"], tp, dh.ols,
                                  train_mask=ok_train & dh.not_covid(g["period_end"]), min_train_periods=12)
            D.loc[g.index, name + "_x"] = np.exp(fx_)
        g = D[D.key == k]
        for name, cols in LEVELS.items():
            ok_train = ~g["scope_bad"]
            D.loc[g.index, name] = dh.walk_forward(g["y"], g[cols], g["zero"], g["period_end"], tp, dh.ols,
                                                   train_mask=ok_train, min_train_periods=12)
            D.loc[g.index, name + "_x"] = dh.walk_forward(
                g["y"], g[cols], g["zero"], g["period_end"], tp, dh.ols,
                train_mask=ok_train & dh.not_covid(g["period_end"]), min_train_periods=12)

    # ---------- Stage 3: pooled machine-learning models (one model across the six companies)
    P = D[D.key.isin(primary)].copy()
    tp = sorted(P.loc[P.y.notna() & (SHOW | ~P.holdout), "period_end"].unique())
    imp = []
    ML = {}
    for label, cols in (("", STEAM_IN + OTHER_IN), ("_nosteam", OTHER_IN)):
        models = {**dh.linear_models(), **dh.tree_models()}
        for mname, mk in models.items():
            keep = imp if (label == "" and mname in ("ridge", "forest")) else None
            if keep is not None:
                keep.append(("MODEL", mname))
            f = dh.walk_forward(P["dy"], P[cols], P["base"], P["period_end"], tp, mk,
                                train_mask=~P["scope_bad"], min_train_periods=16, keep_importance=keep)
            D.loc[P.index, "ml_" + mname + label] = np.exp(f)
            ML["ml_" + mname + label] = cols
    print("\nPooled models: %d rows, %d inputs with Steam (%s), %d without"
          % (int(P[STEAM_IN + OTHER_IN + ["dy"]].notna().all(axis=1).sum()), len(STEAM_IN + OTHER_IN),
             ", ".join(STEAM_IN + OTHER_IN), len(OTHER_IN)))

    combo_names = list(COMBOS) + list(LEVELS)
    ml_names = list(ML)
    fitted = combo_names + ml_names
    # best linear + best tree average, chosen on pre-holdout rows of the pool only
    pre = D.key.isin(primary) & ~D.holdout & D.y.notna() & ~D.scope_bad

    def pool_miss(fn, mask):
        r = mask & D[fn].notna()
        return float(pct_miss(D.loc[r, fn], D.loc[r, "y"]).mean()) if r.sum() else np.inf
    common_ml = pre & D[ml_names].notna().all(axis=1)
    best_lin = min(["ml_ridge", "ml_lasso"], key=lambda f: pool_miss(f, common_ml))
    best_tree = min(["ml_tree", "ml_forest", "ml_boost"], key=lambda f: pool_miss(f, common_ml))
    D["ml_average"] = (D[best_lin] + D[best_tree]) / 2
    D["ml_average_nosteam"] = (D[best_lin + "_nosteam"] + D[best_tree + "_nosteam"]) / 2
    fitted += ["ml_average", "ml_average_nosteam"]
    print("Average model = %s and %s (chosen on pooled rows before the holdout)" % (best_lin, best_tree))

    # ---------- Set B: combinations and level models with the no-fit forecasters, same rows.
    #            Set M: the same plus the pooled machine-learning models (a shorter set, because
    #            those need 16 pooled quarters of training and Wikipedia views start in mid 2015).
    print("=== Set B: fitted combinations and no-fit forecasters on the same quarters ===")
    setB = D[combo_names].notna().all(axis=1)
    setM = D[fitted].notna().all(axis=1)
    for k in primary:
        rows, srows = table(D, k, NOFIT + combo_names, "B", setB)
        allsum += rows
        allsimple += [dict(x) for x in srows]
        if rows:
            show(pd.DataFrame(rows), NOFIT + combo_names, k + " (set B)")
        rows, srows = table(D, k, NOFIT + fitted, "M", setM)
        allsum += rows
        allsimple += [dict(x) for x in srows]
        if rows:
            show(pd.DataFrame(rows), ml_names + ["ml_average", "ml_average_nosteam"], k + " (set M)")
    # pooled view of set B (all six companies' rows together)
    D["key_all"] = "ALL"
    Dp = D[D.key.isin(primary)].copy()
    Dp["key"] = "ALL|pooled"
    rows, srows = table(Dp, "ALL|pooled", NOFIT + combo_names, "B", setB.reindex(Dp.index))
    allsum += rows
    if rows:
        show(pd.DataFrame(rows), NOFIT + combo_names, "ALL companies pooled (set B)")
    rows, srows = table(Dp, "ALL|pooled", NOFIT + fitted, "M", setM.reindex(Dp.index))
    allsum += rows
    if rows:
        show(pd.DataFrame(rows), NOFIT + fitted, "ALL companies pooled (set M)")
    rowsA, _ = table(Dp, "ALL|pooled", NOFIT, "A")
    allsum += rowsA
    show(pd.DataFrame(rowsA), NOFIT, "ALL six companies pooled (set A)")
    # refitted without 2020 to 2023 (combinations only)
    xnames = [c + "_x" for c in combo_names]
    print("\nCombinations refitted without 2020 to 2023, scored outside those years (pooled rows):")
    rows, _ = table(Dp, "ALL|pooled", xnames, "B_refit_ex", None)
    allsum += rows
    if rows:
        df = pd.DataFrame(rows)
        show(df[df.era.isin(["ex2020_23", "2024on", "holdout"])], xnames, "refit")

    SUM = pd.DataFrame(allsum)

    # ---------- naming the forecasters (only in the --no-holdout run; then frozen on disk)
    fz_path = HERE / "frozen_choices.json"
    if not SHOW:
        frozen = {"note": "written by the --no-holdout run on 22 Nov 2026; do not edit",
                  "sees_bar": SEES_BAR, "margin": MARGIN, "named": {}}
        for k in keys:
            a = SUM[(SUM.key == k) & (SUM.set == "A") & SUM.forecaster.isin(NOFIT)]
            n_all = a.loc[a.era == "all", "n"].max() if len(a) else 0
            rank = {}
            for fn in NOFIT:
                r = []
                for era in ("all", "ex2020_23"):
                    x = a[(a.forecaster == fn) & (a.era == era)]
                    if len(x):
                        r.append(x.miss.iloc[0] / max(x.miss_simple.iloc[0], 1e-9))
                rank[fn] = float(np.mean(r)) if r else np.inf
            if not len(a) or n_all < 12:
                nf, why = "nf_avg_q", "fewer than 12 quarters before the holdout: default (solo signal)"
            else:
                nf, why = min(rank, key=rank.get), "lowest miss relative to the hardest simple forecast, all and ex-2020-23 averaged"
            # fitted pick: the fitted model that beats the named no-fit forecaster by the largest
            # margin (at least 5% of the miss on both views) on the same rows before the holdout.
            # It COUNTS as a named challenger only with 12 scored quarters on both views;
            # otherwise it is frozen and reported for information only.
            ch, counts, chwhy = None, False, "no fitted model beat the no-fit forecaster by 5% on both views"
            best, bm = None, None
            for fn in [f for f in fitted if "nosteam" not in f and not f.startswith("w_") and f != "l_launch_only"]:
                b = SUM[(SUM.key == k) & (SUM.set == ("M" if fn.startswith("ml_") else "B"))]
                ok, rel, ns = True, [], []
                for era in ("all", "ex2020_23"):
                    x = b[(b.forecaster == fn) & (b.era == era)]
                    z = b[(b.forecaster == nf) & (b.era == era)]
                    if not len(x) or not len(z) or x.miss.iloc[0] > (1 - MARGIN) * z.miss.iloc[0]:
                        ok = False
                    else:
                        rel.append(x.miss.iloc[0] / z.miss.iloc[0])
                        ns.append(int(x.n.iloc[0]))
                if ok and (bm is None or np.mean(rel) < bm):
                    best, bm, bn = fn, float(np.mean(rel)), ns
            if best:
                ch, counts = best, min(bn) >= 12
                chwhy = ("beat the no-fit forecaster by at least 5%% of the miss on both views before the holdout "
                         "(quarters scored: %d all, %d outside 2020-23)%s"
                         % (bn[0], bn[1], "" if counts else "; fewer than 12 on a view, so information only"))
            frozen["named"][k] = {"no_fit": nf, "why": why, "rank": {a_: round(b_, 2) for a_, b_ in rank.items()},
                                  "fitted_challenger": ch, "challenger_counts": counts, "challenger_why": chwhy}
        json.dump(frozen, open(fz_path, "w"), indent=1)
    frozen = json.load(open(fz_path))
    dh.frozen_choices(
        target="reported figure per company (see panel.csv), quarter-on-quarter log change for fitted models",
        simple_forecasts=", ".join(SIMPLES) + " (the hardest on the scored rows decides)",
        no_fit_candidates=", ".join(NOFIT),
        combinations=json.dumps(COMBOS),
        level_models=json.dumps(LEVELS),
        pooled_models="ridge, lasso (shrinkage searched in training only); tree depth 2; forest 200x3; boosting 50x2 lr 0.05; with and without the Steam inputs",
        min_training="12 quarters for combinations, 16 for pooled models",
        named=json.dumps(frozen["named"], indent=1))

    # ---------- verdict table for the named forecasters
    print("\n=== Named forecasters (frozen before the holdout) ===")
    vt = []
    for k in keys:
        nm = frozen["named"][k]
        for role, fn, st in (("no-fit, full lead", nm["no_fit"], "A"),
                             ("fitted pick" + ("" if nm.get("challenger_counts") else " (information only)"),
                              nm["fitted_challenger"], "M" if str(nm["fitted_challenger"]).startswith("ml_") else "B"),
                             ("named no-fit on the fitted pick's rows", nm["no_fit"] if nm["fitted_challenger"] else None,
                              "M" if str(nm["fitted_challenger"]).startswith("ml_") else "B")):
            if not fn:
                continue
            x = SUM[(SUM.key == k) & (SUM.set == st) & (SUM.forecaster == fn)]
            row = {"key": k, "role": role, "forecaster": fn}
            for era in ("all", "ex2020_23", "2024on", "holdout"):
                z = x[x.era == era]
                row[era] = "%d/%d %.1f v %.1f (%s)" % (z.wins.iloc[0], z.n.iloc[0], z.miss.iloc[0], z.miss_simple.iloc[0],
                                                     z.hardest_simple.iloc[0]) if len(z) else "-"
                if len(z):
                    row[era + "_n"], row[era + "_wins"] = int(z.n.iloc[0]), int(z.wins.iloc[0])
                    row[era + "_miss"], row[era + "_simple"] = z.miss.iloc[0], z.miss_simple.iloc[0]
                    row[era + "_dir"] = z.direction.iloc[0]
                    row[era + "_big"] = "%d/%d" % (z.big_wins.iloc[0], z.big_n.iloc[0])
            vt.append(row)
    VT = pd.DataFrame(vt)
    print(VT[["key", "role", "forecaster"] + [c for c in ("all", "ex2020_23", "2024on", "holdout") if c in VT]].to_string(index=False))
    print(VT[["key", "forecaster"] + [c for c in VT.columns if c.endswith("_dir") or c.endswith("_big")]].to_string(index=False))
    VT.to_csv(HERE / "verdict_stats.csv", index=False)

    # ---------- what the Steam data adds to a fitted model: with against without, same rows
    print("\n=== With against without the Steam inputs (pooled rows, set M) ===")
    setB = setM
    pairs = [("c_players", "w_drift"), ("c_players_wiki", "w_wiki"), ("c_players_fx", "w_fx"),
             ("c_players_rev", "w_rev"), ("l_players_surge", "l_launch_only")] + [(m, m + "_nosteam") for m in
                                           ("ml_ridge", "ml_lasso", "ml_tree", "ml_forest", "ml_boost", "ml_average")]
    pr = []
    for era, em in eras(Dp).items():
        r = em & setB.reindex(Dp.index) & Dp.y.notna() & ~Dp.scope_bad
        for w_, wo in pairs:
            e1, e0 = pct_miss(Dp.loc[r, w_], Dp.loc[r, "y"]), pct_miss(Dp.loc[r, wo], Dp.loc[r, "y"])
            pr.append({"era": era, "with_steam": w_, "n": int(r.sum()), "miss_with": round(e1.mean(), 1),
                       "miss_without": round(e0.mean(), 1), "with_closer": int((e1 < e0).sum())})
    PR = pd.DataFrame(pr)
    print(PR.pivot(index="with_steam", columns="era", values=["miss_with", "miss_without"]).to_string())
    PR.to_csv(HERE / "with_without_steam.csv", index=False)

    # ---------- importance: what the pooled models used
    cur, acc = None, {}
    for item in imp:
        if item[0] == "MODEL":
            cur = item[1]
            continue
        for a_, b_ in item[1].items():
            acc.setdefault(cur, {}).setdefault(a_, []).append(b_)
    IM = pd.DataFrame({m: {a_: round(float(np.mean(v)), 3) for a_, v in d.items()} for m, d in acc.items()})
    print("\nShare of each pooled model's weight by input (average over all fits):")
    print(IM.to_string())
    IM.to_csv(HERE / "importance.csv")

    # ---------- timeline: the named no-fit forecaster with one, two and three months of the quarter
    print("\n=== Timeline: named no-fit forecaster using only the first 1, 2 or all 3 months ===")
    tl = []
    for k in keys:
        fn = frozen["named"][k]["no_fit"]
        trio = [fn + "_1m", fn + "_2m", fn]
        for era, em in eras(D).items():
            res, _ = score_rows(D, trio, (D.key == k) & em)
            for x, months in zip(res, (1, 2, 3)):
                tl.append({"key": k, "era": era, "months_used": months, "n": x["n"], "wins": x["wins"],
                           "miss": x["miss"], "miss_simple": x["miss_simple"]})
    TL = pd.DataFrame(tl)
    if len(TL):
        TL["cell"] = TL.wins.astype(str) + "/" + TL.n.astype(str) + " " + TL.miss.astype(str) + " v " + TL.miss_simple.astype(str)
        print(TL.pivot(index=["key", "months_used"], columns="era", values="cell").to_string())
        TL.drop(columns="cell").to_csv(HERE / "timeline.csv", index=False)

    # ---------- lead, by script
    print("\n=== Lead in days: from the day the signal is complete to the day the figure is first public ===")
    L = D[D.y.notna() & D.figure_first_public.notna() & (D.lead_days_3m < 200)]   # drops figures first printed a year later as comparatives
    lead = L.groupby("key").agg(quarters=("lead_days_3m", "count"),
                                lead3_min=("lead_days_3m", "min"), lead3_median=("lead_days_3m", "median"),
                                lead3_max=("lead_days_3m", "max"), lead2_median=("lead_days_2m", "median"))
    L24 = L[L.period_end >= "2024"]
    lead["lead3_min_2024on"] = L24.groupby("key")["lead_days_3m"].min()
    lead["lead3_median_2024on"] = L24.groupby("key")["lead_days_3m"].median()
    lead["early_disclosures"] = D[D.early_disclosure_date.notna()].groupby("key")["period_end"].count()
    print(lead.to_string())
    lead.to_csv(HERE / "lead.csv")
    # share of the quarter public at two points: quarter end, and 14 days before the release
    print("Months of the quarter public: at quarter end all three (the monthly row appears after the month closes;"
          " exact delay unverified, the hourly feed is live); 14 days before the release also all three in every case"
          " where the release is more than 14 days after quarter end (%d of %d quarters)."
          % (int((L.lead_days_3m > 14).sum()), len(L)))

    # ---------- sign of recent misses for the named no-fit forecaster
    print("\n=== Signed misses (forecast minus reported, %) of the named no-fit forecaster, latest quarters shown ===")
    for k in keys:
        fn = frozen["named"][k]["no_fit"]
        g = D[(D.key == k) & D.y.notna() & D[fn].notna() & (SHOW | ~D.holdout)].tail(8)
        s = ((g[fn] - g.y) / g.y * 100).round(0).astype(int).tolist()
        print("  %-42s %s  %s" % (k, fn, s))

    # ---------- Ubisoft: the company's own quarter target (guidance), for information
    try:
        gd = pd.read_csv(HERE / "reported" / "ubisoft_guidance.csv", dtype=str)
        nums = gd.company_target_eur_m.str.extract(r"^(?:about )?(\d+)(?: to (\d+))?")
        gd["mid"] = nums.astype(float).mean(axis=1)
        gd = gd[gd.company_target_eur_m.str.match(r"^(about \d+|\d+ to \d+)")]
        u = D[D.key == "ubisoft|net_bookings"].merge(gd[["period_end", "mid"]], on="period_end")
        u = u[u.y.notna() & (SHOW | ~u.holdout)]
        fn = frozen["named"]["ubisoft|net_bookings"]["no_fit"]
        u = u[u[fn].notna()]
        side = (np.sign(u[fn] - u.mid) == np.sign(u.y - u.mid))
        print("\n=== Ubisoft net bookings against the company's own quarter target (%d quarters) ===" % len(u))
        print("  target's own average miss %.1f%% | %s average miss %.1f%% | forecaster on the right side of the target in %d of %d"
              % (pct_miss(u.mid, u.y).mean(), fn, pct_miss(u[fn], u.y).mean(), int(side.sum()), len(u)))
        o = u[dh.not_covid(u.period_end)]
        so = side[dh.not_covid(u.period_end)]
        print("  outside 2020 to 2023: target miss %.1f%% | forecaster %.1f%% | right side %d of %d"
              % (pct_miss(o.mid, o.y).mean(), pct_miss(o[fn], o.y).mean(), int(so.sum()), len(o)))
    except Exception as e:                                   # information only
        print("guidance check skipped:", e)

    # ---------- save
    SUM.to_csv(HERE / "summary.csv", index=False)
    pd.DataFrame(allsimple).to_csv(HERE / "simple_misses.csv", index=False)
    keep = ["company", "figure", "period_end", "holdout", "scope_bad", "release_date", "figure_first_public",
            "lead_days_3m", "y"] + SIMPLES + NOFIT + ["nf_avg_q_2m", "nf_avg_y_2m"] + fitted
    F = D[keep].copy()
    if not SHOW:
        F = F[~F.holdout]
    F.round(2).to_csv(HERE / "forecasts.csv", index=False)
    feat = ["company", "figure", "period_end", "y", "avg", "peak", "surge", "avg_2m", "wiki", "fx", "launch",
            "launch_titles", "signal_public_3m", "signal_public_2m", "release_date", "early_disclosure_date"]
    D[feat].round(3).to_csv(HERE / "features.csv", index=False)
    print("\nVersions tried: %d no-fit, %d combinations (+%d refits), %d pooled models; %d simple forecasts"
          % (len(NOFIT), len(combo_names), len(combo_names), len(ml_names) + 2, len(SIMPLES)))


if __name__ == "__main__":
    main()
