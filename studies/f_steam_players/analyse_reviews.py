"""Review-count extension of the Steam test (studies/f_steam_players).

Question: do monthly counts of user reviews on Steam (a rough proxy for copies SOLD, because
only owners can review) forecast the revenue figure a game company reports, before it reports,
and do they do better than the player counts (activity) tested earlier?

Run:  .venv/Scripts/python -I studies/f_steam_players/analyse_reviews.py --no-holdout
          (the last eight reported quarters of every company are blanked on loading, so nothing
          computed or printed can contain them; writes reviews_frozen_choices.json)
      .venv/Scripts/python -I studies/f_steam_players/analyse_reviews.py
          (scores the last eight quarters once, using the frozen choices; refuses to run without them)

HOLDOUT WARNING. The last eight quarters were already scored once for the player-count
forecasters, and those results were read before this script was written. They are therefore NOT a
clean holdout for this family of signals. The masking is still done so that the review choices
themselves cannot be tuned on them.

Everything below was written down BEFORE any scoring.

Simple forecasts to beat (all five scored on the same rows; the hardest on the rows of a view decides):
  level     same as last quarter
  growth    same year-on-year growth as last quarter
  year_ago  same as the same quarter a year ago
  avg4      average of the last four quarters
  avg2y     average of the same quarter in the last two years

No-fit review forecasters. S = reviews in the quarter, in four kinds:
  tot_all   positive + negative, games and add-ons      pos_all   positive only, games and add-ons
  tot_base  positive + negative, games only             pos_base  positive only, games only
  rv_<S>_s  S this quarter x average of (reported figure / S) over the last four quarters   CANDIDATE
  rv_<S>_y  figure a year ago x S this quarter / S a year ago                               CANDIDATE
  rv_<S>_q  last quarter's figure x S this quarter / S last quarter       scored for the record only
            (last quarter's ratio alone was the worst form in the player test)
Timing versions of each: "" = the full quarter, "_2m" = its first two months, "_qp" = the quarter
plus one more month where that month ended at least 14 days before results (see build_review_panel.py).
Blend, named in advance: the average of the named review forecaster and the player forecaster
named in frozen_choices.json (its values are taken from forecasts.csv).

Rule for naming one review forecaster per company (applied by this script in the --no-holdout run):
  among the eight candidates at full-quarter timing, the one with the lowest average miss on the
  rows BEFORE the holdout and OUTSIDE 2020 to 2023 (CD Projekt's Q4 2020 launch quarter falls
  inside those years and so is left out too), provided at least 12 such rows exist. With fewer,
  the default by kind of business: rv_tot_all_s for the paid-game companies (Paradox, CD Projekt,
  11 bit), rv_tot_base_s for the others (they have no add-on list here, so "all" = "base").

Inputs public on the forecast date only. A lagged reported figure is used only if its first
publication date is strictly before the first publication of the quarter being forecast;
otherwise every forecast that needs it is blank for that quarter. (Paradox's 2015 quarters were
first printed in 2016 and 2017 reports; 11 bit's fourth quarters come with the annual report in
March or April.) Where the first-publication date of an old quarter is unknown it is taken to be
the first known date of a later quarter (an assumption: 11 bit Q1 to Q3 2015, Krafton Q1 2021).
The lead is measured from the later of the signal date and the release of the newest lagged figure.

A "win" = closer to the reported figure than the hardest simple forecast. Misses are in percent
of the reported figure.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import deep_helpers as dh  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
pd.set_option("display.width", 260, "display.max_columns", 60, "display.max_rows", 500)
SHOW = dh.SHOW_HOLDOUT
SIMPLES = ["level", "growth", "year_ago", "avg4", "avg2y"]
SER = ["tot_all", "pos_all", "tot_base", "pos_base"]
CAND = ["rv_%s_%s" % (s, k) for s in SER for k in ("s", "y")]
RECORD = ["rv_%s_q" % s for s in SER]
LAGS_ALL = (1, 2, 3, 4, 5, 8)
PAID = ("paradox", "cdprojekt", "11bit")
NAMES = {"paradox": "Paradox Interactive", "11bit": "11 bit studios", "cdprojekt": "CD Projekt",
         "pearlabyss": "Pearl Abyss", "krafton": "Krafton", "ubisoft": "Ubisoft"}
FZ = HERE / "reviews_frozen_choices.json"
PLAYER_FZ = json.load(open(HERE / "frozen_choices.json"))["named"]


def pct_miss(f, a):
    return (f - a).abs() / a * 100


# ------------------------------------------------------------------ working table
def load():
    p = pd.read_csv(HERE / "panel.csv", dtype={"release_date": str, "period_end": str, "figure_first_public": str})
    r = pd.read_csv(HERE / "reviews_panel.csv", dtype={"period_end": str, "results_date_used": str})
    fc = pd.read_csv(HERE / "forecasts.csv", dtype={"period_end": str})
    fc = fc[["company", "figure", "period_end"] + [c for c in fc.columns if c.startswith("nf_")]]   # never its y column
    out = []
    for (c, f), g in p.groupby(["company", "figure"], sort=False):
        rr = r[(r.company == c) & (r.figure == f)].set_index("period_end")
        if not len(rr):
            continue
        g = g.set_index("period_end").sort_index()
        full = list(pd.date_range(g.index[0], max(g.index[-1], rr.index.max()), freq="QE").strftime("%Y-%m-%d"))
        rep = list(g.index[g["reported"].notna()])
        role = g["role"].dropna().iloc[0]
        g = g.reindex(full)
        g["company"], g["figure"], g["role"] = c, f, role
        g["holdout"] = g.index.isin(rep[-8:])
        g["live"] = g.index > rep[-1]
        g["y"] = g["reported"]
        if not SHOW:
            g.loc[g["holdout"], "y"] = np.nan              # blanked: nothing downstream can contain it
        g = g.drop(columns=["reported"])
        g = g.join(rr.drop(columns=["company", "figure"]))
        ff = fc[(fc.company == c) & (fc.figure == f)].set_index("period_end").drop(columns=["company", "figure"])
        g = g.join(ff)
        # first publication date of each quarter's figure
        A = pd.to_datetime(g["figure_first_public"].str[:10], errors="coerce")
        A = A.where(A.notna(), pd.to_datetime(g["results_date_used"], errors="coerce"))
        g["date_assumed"] = A.isna() & g.index.isin(rep)
        A = A.where(~g["date_assumed"], A.bfill())           # unknown old date -> first known later date
        g["A"] = A
        ylag, alag = {}, {}
        for k in LAGS_ALL:
            ok = g["A"].shift(k) < g["A"]                    # public strictly before this quarter's figure
            ylag[k] = g["y"].shift(k).where(ok)
            alag[k] = g["A"].shift(k)
        g["level"] = ylag[1]
        g["growth"] = ylag[4] * ylag[1] / ylag[5]
        g["year_ago"] = ylag[4]
        g["avg4"] = sum(ylag[k] for k in (1, 2, 3, 4)) / 4
        g["avg2y"] = (ylag[4] + ylag[8]) / 2
        for s in SER:
            for tag in ("", "_2m", "_qp"):
                S = g[s + tag].where(g[s + tag] > 0)
                g["rv_%s_q%s" % (s, tag)] = ylag[1] * S / S.shift(1)
                g["rv_%s_y%s" % (s, tag)] = ylag[4] * S / S.shift(4)
                g["rv_%s_s%s" % (s, tag)] = S * sum(ylag[k] / S.shift(k) for k in (1, 2, 3, 4)) / 4
        for s in ("tot_all", "pos_all"):                     # spike-adjusted signal, ratios unchanged
            S, Sa = g[s].where(g[s] > 0), g[s + "_adj"].where(g[s + "_adj"] > 0)
            g["rv_%s_s_adj" % s] = Sa * sum(ylag[k] / S.shift(k) for k in (1, 2, 3, 4)) / 4
            g["rv_%s_y_adj" % s] = ylag[4] * Sa / S.shift(4)
        # dates: newest lagged figure needed by each form, and the signal dates
        g["lag_pub_s"] = pd.concat([alag[k] for k in (1, 2, 3, 4)], axis=1).max(axis=1)
        g["lag_pub_y"] = alag[4]
        g["lag_pub_q"] = alag[1]
        # for descriptive checks (changes), unmasked
        g["dy"] = np.log(g["y"] / g["y"].shift(1))
        g["dy_yoy"] = np.log(g["y"] / g["y"].shift(4))
        g["base1"] = np.log(ylag[1])
        g["scope_bad"] = g["scope_change"].fillna("") != ""
        g = g.replace([np.inf, -np.inf], np.nan)
        out.append(g.reset_index().rename(columns={"index": "period_end"}))
    D = pd.concat(out, ignore_index=True)
    D["key"] = D["company"] + "|" + D["figure"]
    return D


def views(D):
    yr = D["period_end"].str[:4]
    v = {"all": pd.Series(True, index=D.index),
         "outside 2020-23": dh.not_covid(D["period_end"]),
         "before holdout, outside 2020-23": dh.not_covid(D["period_end"]) & ~D["holdout"],
         "2024 on": yr >= "2024"}
    if SHOW:
        v["last eight"] = D["holdout"]
    return v


def score_rows(D, fnames, rows, need=None):
    """Like for like: only rows where every forecaster in `need` (default fnames) and every simple
    forecast exists. -> (result dicts, {simple: miss}, n)."""
    need = (need or fnames) + SIMPLES
    r = rows & D["y"].notna() & D[need].notna().all(axis=1) & ~D["scope_bad"]
    n = int(r.sum())
    if n == 0:
        return [], {}, 0
    a = D.loc[r, "y"]
    es = {s: pct_miss(D.loc[r, s], a) for s in SIMPLES}
    sm = {s: float(es[s].mean()) for s in SIMPLES}
    hard = min(sm, key=sm.get)
    res = []
    for fn in fnames:
        e = pct_miss(D.loc[r, fn], a)
        d = {"forecaster": fn, "n": n, "wins": int((e < es[hard]).sum()),
             "win_share": round(float((e < es[hard]).mean()), 2), "miss": round(float(e.mean()), 1),
             "median_miss": round(float(e.median()), 1),
             "hardest_simple": hard, "miss_simple": round(sm[hard], 1)}
        for s in SIMPLES:
            d["wins_v_" + s] = int((e < es[s]).sum())
            d["miss_" + s] = round(sm[s], 1)
        res.append(d)
    return res, sm, n


def cell(x):
    return "%d/%d %.1f v %.1f (%s)" % (x["wins"], x["n"], x["miss"], x["miss_simple"], x["hardest_simple"])


def main():
    D = load()
    keys = list(dict.fromkeys(D["key"]))
    primary = [k for k in keys if D.loc[D.key == k, "role"].iloc[0] == "primary"]
    print("Holdout shown:", SHOW, "| figures:", keys)
    if SHOW and not FZ.exists():
        sys.exit("reviews_frozen_choices.json is missing: run with --no-holdout first.")
    V = views(D)

    # ---------- 1. does the review count see the company? (rows before the holdout only)
    print("\n=== Does it see the company? Correlation of quarter-on-quarter changes in the reported figure with"
          " changes in each signal, quarters before the holdout ===")
    for c in SER + ["tot_all_s1", "tot_all_s2", "avg", "peak"]:
        D["d_" + c] = D.groupby("key")[c].transform(lambda s: np.log(s.where(s > 0) / s.where(s > 0).shift(1)))
        D["y_" + c] = D.groupby("key")[c].transform(lambda s: np.log(s.where(s > 0) / s.where(s > 0).shift(4)))
    D = D.replace([np.inf, -np.inf], np.nan)
    sees = []
    for k in keys:
        g = D[(D.key == k) & ~D.holdout & ~D.live & ~D.scope_bad]
        cols = ["d_" + c for c in SER + ["tot_all_s1", "tot_all_s2", "avg", "peak"]]
        x = g[["dy"] + cols].dropna()
        row = {"key": k, "quarters": len(x)}
        for c in cols:
            row[c[2:]] = round(float(x["dy"].corr(x[c])), 2) if len(x) >= 5 else np.nan
        x = g[["dy_yoy", "y_tot_all", "y_pos_all", "y_peak"]].dropna()
        row["yoy_quarters"] = len(x)
        for c in ("y_tot_all", "y_pos_all", "y_peak"):
            row["yoy_" + c[2:]] = round(float(x["dy_yoy"].corr(x[c])), 2) if len(x) >= 5 else np.nan
        ratio = (g["y"] / g["tot_all"].where(g["tot_all"] > 0)).dropna()
        row["ratio_move_pct"] = round(float(np.log(ratio).diff().abs().median() * 100), 1) if len(ratio) > 4 else np.nan
        row["figure_move_pct"] = round(float(g["dy"].abs().median() * 100), 1)
        sees.append(row)
    sees = pd.DataFrame(sees).set_index("key")
    print(sees.to_string())
    print("tot_all_s1 / _s2 = the review window moved one / two months later (delay check): if these are higher"
          " than tot_all, reviews trail purchases by about that much.")
    print("ratio_move_pct = typical quarterly change in revenue per review; figure_move_pct = typical quarterly"
          " change in the figure. Fewer than about 12 quarters: too few to judge.")
    sees.to_csv(HERE / "reviews_sees_company.csv")

    # ---------- 2. set A: every no-fit review form, the named player forecaster, all five simple forecasts
    for k in keys:
        pf = PLAYER_FZ.get(k, {}).get("no_fit")
        D.loc[D.key == k, "player"] = D.loc[D.key == k, pf] if pf in D else np.nan
        # the player forecaster's lagged figures must have been public too
        D.loc[D.key == k, "player"] = D.loc[D.key == k, "player"].where(D.loc[D.key == k, "avg4"].notna())

    def cands(k):
        g = D[D.key == k]
        same = bool(np.allclose(g["tot_all"].fillna(-1), g["tot_base"].fillna(-1)))
        return [c for c in CAND if not (same and "_all_" in c)], same

    allsum = []
    setA = {}
    for k in keys:
        cs, same = cands(k)
        rec = [c for c in RECORD if c.replace("_q", "_s") in cs]
        setA[k] = cs + rec + ["player"]
        for vn, vm in V.items():
            res, sm, n = score_rows(D, cs + rec + ["player"], (D.key == k) & vm)
            for x in res:
                allsum.append({"key": k, "set": "A", "view": vn, **x})

    # ---------- 3. naming (only in the --no-holdout run; then frozen on disk)
    if not SHOW:
        S0 = pd.DataFrame(allsum)
        frozen = {"note": "written by analyse_reviews.py --no-holdout on 23 Nov 2026, with the last eight quarters "
                          "blanked; do not edit. The last eight quarters had already been scored for the player "
                          "forecasters, so they are not a clean holdout for this family.",
                  "rule": "lowest average miss before the holdout and outside 2020 to 2023 among the candidates, "
                          "if at least 12 such quarters; else the default by kind of business",
                  "named": {}}
        for k in keys:
            cs, same = cands(k)
            comp = k.split("|")[0]
            default = "rv_tot_all_s" if (comp in PAID and "rv_tot_all_s" in cs) else "rv_tot_base_s"
            a = S0[(S0.key == k) & (S0["view"] == "before holdout, outside 2020-23") & S0.forecaster.isin(cs)]
            n = int(a.n.max()) if len(a) else 0
            rank = {r.forecaster: r.miss for r in a.itertuples()}
            if n >= 12:
                nm, why = min(rank, key=rank.get), "lowest average miss on %d quarters before the holdout and outside 2020 to 2023" % n
            else:
                nm, why = default, "only %d quarters before the holdout and outside 2020 to 2023 (12 needed): default by kind of business" % n
            frozen["named"][k] = {"review_forecaster": nm, "why": why, "quarters_used": n, "miss_by_candidate": rank,
                                  "hardest_simple_there": (a.hardest_simple.iloc[0] + " %.1f" % a.miss_simple.iloc[0]) if len(a) else None,
                                  "player_forecaster": PLAYER_FZ.get(k, {}).get("no_fit"),
                                  "blend": "average of the two"}
        json.dump(frozen, open(FZ, "w"), indent=1)
    frozen = json.load(open(FZ))
    dh.frozen_choices(simple_forecasts=", ".join(SIMPLES) + " (the hardest on the scored rows decides)",
                      candidates=", ".join(CAND), scored_for_the_record=", ".join(RECORD),
                      timing="full quarter (named), first two months, quarter plus one month",
                      blend="average of the named review forecaster and the named player forecaster",
                      named=json.dumps({k: (v["review_forecaster"], v["why"]) for k, v in frozen["named"].items()}, indent=1))

    for k in keys:
        nm = frozen["named"][k]["review_forecaster"]
        i = D.key == k
        D.loc[i, "review"] = D.loc[i, nm]
        D.loc[i, "review_2m"] = D.loc[i, nm + "_2m"]
        D.loc[i, "review_qp"] = D.loc[i, nm + "_qp"]
        D.loc[i, "blend"] = (D.loc[i, nm] + D.loc[i, "player"]) / 2
        form = nm[-1]
        D.loc[i, "lag_pub"] = D.loc[i, "lag_pub_" + form]
        for tag, col in (("3m", "rev_public_3m"), ("2m", "rev_public_2m"), ("qp", "rev_public_qp")):
            fdate = pd.concat([pd.to_datetime(D.loc[i, col]), D.loc[i, "lag_pub"]], axis=1).max(axis=1)
            D.loc[i, "lead_" + tag] = (D.loc[i, "A"] - fdate).dt.days
            if tag == "3m":
                D.loc[i, "lead_set_by_lagged_figure"] = D.loc[i, "lag_pub"] > pd.to_datetime(D.loc[i, col])

    # ---------- 4. tables
    print("\n=== Set A: every review form, the player forecaster and the blend, on the same quarters ===")
    print("cell: wins/quarters, average miss % v the hardest simple forecast's miss % (which one)")
    for k in keys:
        fl = setA[k] + ["blend"]
        rows = []
        for vn, vm in V.items():
            res, sm, n = score_rows(D, fl, (D.key == k) & vm)
            for x in res:
                rows.append({"key": k, "set": "A2", "view": vn, **x})
        allsum += rows
        if rows:
            df = pd.DataFrame(rows)
            t = df.assign(c=[cell(x) for x in rows]).pivot(index="forecaster", columns="view", values="c")
            t = t.reindex(index=fl, columns=[v for v in V if v in t.columns])
            print("\n" + k + "   named review forecaster: " + frozen["named"][k]["review_forecaster"]
                  + " | player forecaster: " + str(frozen["named"][k]["player_forecaster"]))
            print(t.to_string())
            s1 = df.drop_duplicates("view").set_index("view")[["n"] + ["miss_" + s for s in SIMPLES]]
            print("  average miss % of each simple forecast on those rows:")
            print(s1.to_string())
    SUM = pd.DataFrame(allsum)

    print("\n=== Named forecasters: review, player, blend; wins against EACH simple forecast ===")
    vt = []
    for k in keys:
        for role in ("review", "player", "blend"):
            for vn in V:
                x = SUM[(SUM.key == k) & (SUM.set == "A2") & (SUM["view"] == vn) & (SUM.forecaster == (role if role != "review" else frozen["named"][k]["review_forecaster"]))]
                if len(x):
                    x = x.iloc[0]
                    vt.append({"key": k, "role": role, "forecaster": x.forecaster, "view": vn, "n": x.n, "wins": x.wins,
                               "win_share": x.win_share, "miss": x.miss, "hardest_simple": x.hardest_simple,
                               "miss_simple": x.miss_simple,
                               **{"wins_v_" + s: x["wins_v_" + s] for s in SIMPLES},
                               **{"miss_" + s: x["miss_" + s] for s in SIMPLES}})
    VT = pd.DataFrame(vt)
    print(VT[["key", "role", "forecaster", "view", "n", "wins", "miss", "hardest_simple", "miss_simple"]
             + ["wins_v_" + s for s in SIMPLES]].to_string(index=False))
    VT.to_csv(HERE / "reviews_verdict_stats.csv", index=False)

    # ---------- 5. timing: full quarter, two months, quarter plus
    print("\n=== Timing of the named review forecaster: first two months / full quarter / quarter plus one month"
          " (same quarters) ===")
    tl = []
    for k in keys:
        for vn, vm in V.items():
            res, sm, n = score_rows(D, ["review_2m", "review", "review_qp"], (D.key == k) & vm)
            for x in res:
                tl.append({"key": k, "view": vn, "timing": x["forecaster"], "cell": cell(x), **x})
    TL = pd.DataFrame(tl)
    if len(TL):
        print(TL.pivot(index=["key", "timing"], columns="view", values="cell").reindex(columns=[v for v in V]).to_string())
        TL.drop(columns="cell").to_csv(HERE / "reviews_timing.csv", index=False)
    qp = D[D.y.notna() & D.qp_months.notna()].groupby("key").qp_months.apply(lambda s: "%d of %d quarters have the extra month" % (int((s == 4).sum()), len(s)))
    print(qp.to_string())

    # ---------- 6. lead
    print("\n=== Lead in days of the named review forecaster (from the later of the signal date and the release of"
          " the newest lagged figure it needs, to the first publication of the figure) ===")
    L = D[D.y.notna() & D["review"].notna() & D.lead_3m.notna()]
    lead = L.groupby("key").agg(quarters=("lead_3m", "count"), lead3_min=("lead_3m", "min"),
                                lead3_median=("lead_3m", "median"), lead2_median=("lead_2m", "median"),
                                leadqp_median=("lead_qp", "median"), leadqp_min=("lead_qp", "min"),
                                set_by_lagged_figure=("lead_set_by_lagged_figure", "sum"))
    L24 = L[L.period_end >= "2024"]
    lead["lead3_min_2024on"] = L24.groupby("key")["lead_3m"].min()
    lead["lead3_median_2024on"] = L24.groupby("key")["lead_3m"].median()
    print(lead.to_string())
    lead.to_csv(HERE / "reviews_lead.csv")
    print("date assumed for these reported quarters (first-publication date unknown):",
          D[D.date_assumed][["key", "period_end"]].values.tolist())

    # ---------- 7. sign of the last eleven misses
    print("\n=== Signed misses (forecast minus reported, %): last eleven scored quarters ===")
    signs = []
    for k in keys:
        for role in ("review", "player", "blend"):
            g = D[(D.key == k) & D.y.notna() & D[setA[k] + SIMPLES].notna().all(axis=1) & ~D.scope_bad].tail(11)
            s = ((g[role] - g.y) / g.y * 100).round(0)
            signs.append({"key": k, "role": role, "quarters": len(s), "too_high": int((s > 0).sum()),
                          "too_low": int((s < 0).sum()), "from": g.period_end.min() if len(g) else "",
                          "misses": " ".join("%+d" % v for v in s)})
    SG = pd.DataFrame(signs)
    print(SG.to_string(index=False))
    SG.to_csv(HERE / "reviews_signs.csv", index=False)

    # ---------- 8. fitted models, information only: with reviews, with players, with both, with neither
    print("\n=== Fitted change models (least squares, walk-forward, at least 12 training quarters): information only ===")
    D["const"] = 0.0
    FIT = {"f_neither": ["const"], "f_reviews": ["d_tot_all"], "f_players": ["d_peak"], "f_both": ["d_tot_all", "d_peak"]}
    ft = []
    for k in primary:
        g = D[D.key == k]
        tp = sorted(g.loc[g.y.notna(), "period_end"])
        for name, cols in FIT.items():
            f = dh.walk_forward(g["dy"], g[cols], g["base1"], g["period_end"], tp, dh.ols,
                                train_mask=~g["scope_bad"], min_train_periods=12)
            D.loc[g.index, name] = np.exp(f)
        for vn, vm in V.items():
            res, sm, n = score_rows(D, list(FIT), (D.key == k) & vm, need=list(FIT) + setA[k])
            for x in res:
                ft.append({"key": k, "view": vn, "model": x["forecaster"], "cell": cell(x), **x})
    FT = pd.DataFrame(ft)
    if len(FT):
        print(FT.pivot(index=["key", "model"], columns="view", values="cell").reindex(columns=[v for v in V]).to_string())
        FT.drop(columns="cell").to_csv(HERE / "reviews_fitted.csv", index=False)

    # ---------- 9. the bars
    print("\n=== Bars for an edge (named review forecaster) ===")
    bars = []
    for k in keys:
        x = VT[(VT.key == k) & (VT.role == "review")].set_index("view")
        def ok(v, need_n=12, share=0.70):
            if v not in x.index:
                return None
            r = x.loc[v]
            return bool(r.n >= need_n and r.wins / r.n >= share and r.miss < r.miss_simple)
        b = {"key": k, "all_ok": ok("all"), "outside_ok": ok("outside 2020-23"),
             "pre_outside_ok": ok("before holdout, outside 2020-23"),
             "last8_ok": (bool(x.loc["last eight"].wins >= 5 and x.loc["last eight"].miss < x.loc["last eight"].miss_simple)
                          if "last eight" in x.index else None),
             "lead_min": lead.lead3_min.get(k, np.nan)}
        bars.append(b)
    print(pd.DataFrame(bars).to_string(index=False))

    # ---------- 10. save
    SUM.to_csv(HERE / "reviews_summary.csv", index=False)
    keep = (["company", "figure", "period_end", "holdout", "scope_bad", "A", "lead_3m", "lead_2m", "lead_qp", "y"]
            + SIMPLES + CAND + RECORD + ["player", "review", "review_2m", "review_qp", "blend"] + list(FIT))
    F = D[~D.live][[c for c in keep if c in D]].rename(columns={"A": "figure_first_public"})
    if not SHOW:
        F = F[~F.holdout]
    F.round(2).to_csv(HERE / ("reviews_forecasts.csv" if SHOW else "reviews_forecasts_no_holdout.csv"), index=False)

    # ---------- 11. live forecasts (only after the freeze, in the run that shows the holdout)
    if SHOW:
        print("\n=== LIVE FORECASTS for Q3 2026 (figures not yet reported). These are forecasts, not reported figures ===")
        pm = pd.read_csv(HERE / "players_monthly.csv", dtype={"month": str})
        live = []
        for k in primary:
            g = D[D.key == k]
            lr = g[g.live & (g.period_end == "2026-09-30")]
            if not len(lr):
                continue
            i = lr.index[0]
            comp = k.split("|")[0]
            nm = frozen["named"][k]["review_forecaster"]
            # player forecasters for the live quarter, rebuilt as in build_panel.py / analyse.py
            last4 = g[g.period_end < "2026-09-30"].tail(4)
            q = ["2026-07", "2026-08", "2026-09"]
            gp = pm[(pm.company == comp) & pm.month.isin(q)]
            pl = {}
            for s, col in (("peak", "peak_players"), ("avg", "avg_players")):
                pl["player nf_%s_s" % s] = gp[col].sum() / 3 * float((last4.y / last4[s]).mean())
            row = {"key": k, "due": frozen and str(g.loc[i, "A"].date())}
            vals = {}
            for c in CAND:
                for tag in ("", "_qp", "_2m"):
                    vals[c + tag] = g.loc[i, c + tag]
            for c in ("rv_tot_all_s_adj", "rv_pos_all_s_adj", "rv_tot_all_y_adj", "rv_pos_all_y_adj"):
                vals[c] = g.loc[i, c]
            vals.update(pl)
            pname = "player " + str(frozen["named"][k]["player_forecaster"])
            vals["blend (named review + named player)"] = (vals[nm] + pl.get(pname, np.nan)) / 2
            for s in SIMPLES:
                vals["simple " + s] = g.loc[i, s]
            full = [vals[c] for c in CAND if np.isfinite(vals[c])]
            near = [vals[c + t] for c in CAND for t in ("", "_qp") if np.isfinite(vals[c + t])]
            print("\n%s, period 2026-09-30, results due %s" % (k, row["due"]))
            print("  named review forecaster %s: %.0f" % (nm, vals[nm]))
            print("  range across the eight candidates, full quarter: %.0f to %.0f" % (min(full), max(full)))
            print("  range across the eight candidates, full quarter and quarter-plus: %.0f to %.0f" % (min(near), max(near)))
            for a, b in vals.items():
                print("    %-42s %12.0f" % (a, b))
                live.append({"key": k, "period_end": "2026-09-30", "status": "FORECAST, not a reported figure",
                             "results_due": row["due"], "version": a, "forecast": round(float(b), 0) if np.isfinite(b) else "",
                             "named": a == nm, "made_on": "2026-11-23"})
            print("  review counts behind it (quarter, year-ago quarter):",
                  {s: (g.loc[i, s], g[s].shift(4).loc[i]) for s in SER}, "| spike-adjusted:",
                  g.loc[i, "tot_all_adj"], g.loc[i, "pos_all_adj"])
        pd.DataFrame(live).to_csv(HERE / "reviews_live_forecasts.csv", index=False)
    print("\nVersions: %d candidates + %d for the record, x3 timings; 1 player forecaster and 1 blend per company; "
          "4 fitted models (information only); %d simple forecasts" % (len(CAND), len(RECORD), len(SIMPLES)))


if __name__ == "__main__":
    main()
