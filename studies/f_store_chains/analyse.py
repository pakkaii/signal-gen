"""Pooled store-and-restaurant-chain deep test (version 2 protocol): do alternative activity
signals (store-finder counts, Wikipedia views, web-traffic rank, job postings), alone and with
conventional data, forecast each chain's year-on-year revenue growth?

Run:  .venv/Scripts/python -I studies/f_store_chains/analyse.py [--no-holdout]

Reads panel.csv (build_panel.py), scope_changes.csv, data/ (get_data.py) and the store-count
study's data. Writes features.csv, summary.csv, forecasts.csv, alt_checks.csv, importance.csv,
timeline.csv and verdicts.csv.

Target: the change in year-on-year revenue growth from the previous quarter, in percentage
points (the forecast is last quarter's growth plus the modelled change). Every model is fitted
only on earlier calendar quarters, so no company's future reaches another company's past.
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh   # noqa: E402
import features as F        # noqa: E402
from companies import COMPANIES   # noqa: E402

FIRST_TEST = "2019-03-31"       # calendar quarters to end-2018 are training only
MT_LONG = 8                     # pooled models: at least 8 earlier calendar quarters (several hundred rows)
MT_SHORT = 4                    # inputs that start late (web rank, job postings, store counts)
CONV = ["census", "lag1", "lag4", "gas"]
SEE_BAR = 0.05                  # an input "sees nothing" if both its pooled and its median per-company correlation are at or below this
pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 30)


def main():
    p = F.load_panel()
    p = p[p["period_end"] >= "2014-01-01"].reset_index(drop=True)
    src = F.load()
    L, D = F.build(p, src)
    per, co = p["bucket"], p["company"]
    y, base = p["dy_clean"], p["prev_growth"]
    actual = p["yoy_growth_pct"].where(~p["scope_change"])
    companies = sorted(co.unique())
    dum = pd.DataFrame({"is_restaurant": (p["type"] == "restaurant").astype(float), "is_fuel": (p["type"] == "fuel").astype(float)})

    feats = pd.concat([p[["company", "period_end", "bucket", "release_date", "yoy_growth_pct", "prev_growth", "year_ago_growth", "dy", "scope_change"]],
                       L.add_prefix("lvl_"), D.add_prefix("chg_"), F.public_dates(p, src)], axis=1)
    feats.round(4).to_csv(HERE / "features.csv", index=False)

    ok = y.notna() & base.notna()
    periods_all = sorted(per[ok].unique())
    test_all = [t for t in periods_all if t >= FIRST_TEST]
    pre, hold = dh.split_holdout(test_all)
    test_ex = [t for t in test_all if t[:4] not in dh.COVID]
    notcov = dh.not_covid(per)
    in_pre = per.isin(pre) & ok
    print(f"{len(companies)} companies, {int(ok.sum())} company-quarters with a change in growth; calendar quarters "
          f"{periods_all[0]}..{periods_all[-1]}; tested {test_all[0]}..{test_all[-1]} ({len(test_all)}); holdout {hold[0]}..{hold[-1]}")
    print("rows per holdout quarter:", per[ok & per.isin(hold)].value_counts().sort_index().to_dict())
    lead = (pd.to_datetime(p["release_date"]) - pd.to_datetime(p["period_end"])).dt.days
    print("release, days after quarter end: median", lead.median(), "; by company:", lead.groupby(co).median().astype(int).to_dict())
    # does any training row become public after a row it helps forecast? (calendar buckets against real release dates)
    rd = pd.to_datetime(p["release_date"])
    last_train_release = rd.groupby(per).max().sort_index().cummax().shift(1)
    late = (rd <= per.map(last_train_release)) & per.isin(test_all) & ok
    print(f"tested rows released before the last training row was public: {int(late.sum())} of {int((per.isin(test_all) & ok).sum())}")

    # ---- simple forecasts; the harder one is fixed here, on the quarters before the holdout
    cands = {"same growth as last quarter": p["prev_growth"], "same growth as a year ago": p["year_ago_growth"]}
    nname, naive, nmiss = dh.harder_naive(actual, cands, in_pre & p["year_ago_growth"].notna() & actual.notna())
    ex_rows = in_pre & p["year_ago_growth"].notna() & actual.notna() & notcov
    print("simple forecasts, average miss before the holdout (points of growth):", {k: round(v, 2) for k, v in nmiss.items()},
          "; outside 2020-23:", {k: round(float((v[ex_rows] - actual[ex_rows]).abs().mean()), 2) for k, v in cands.items()}, "-> harder:", nname)
    assert nname == "same growth as last quarter", "the target is built on last quarter's growth; rework the base if this changes"

    # ---- "does the alternative data see the company?" (not a forecast; no versions counted)
    A = np.column_stack([np.ones(len(p)), D[CONV].values])
    m = in_pre & D[CONV].notna().all(axis=1)
    beta = np.linalg.lstsq(A[m.values], y[m].values, rcond=None)[0]
    resid = (y - A @ beta).where(m)
    chk = []
    for a in F.ALT:
        rows = in_pre & D[a].notna()
        need = 6 if a == "store" else 8          # store counts have at most eight quarters before the holdout
        pc = [D.loc[rows & (co == c), a].corr(y[rows & (co == c)]) for c in companies if (rows & (co == c)).sum() >= need]
        pl = [L.loc[rows & (co == c), a].corr(actual[rows & (co == c)]) for c in companies if (rows & (co == c)).sum() >= need]
        chk.append({"input": a, "rows_before_holdout": int(rows.sum()), "companies_with_enough_rows": len(pc),
                    "corr_change_vs_change_in_growth": round(D.loc[rows, a].corr(y[rows]), 3),
                    "median_company_corr_changes": round(float(np.nanmedian(pc)), 3) if pc else np.nan,
                    "share_of_companies_positive": round(float(np.mean(np.array(pc) > 0)), 2) if pc else np.nan,
                    "corr_level_vs_growth": round(L.loc[rows, a].corr(actual[rows]), 3),
                    "median_company_corr_levels": round(float(np.nanmedian(pl)), 3) if pl else np.nan,
                    "corr_with_what_conventional_misses": round(D.loc[rows & resid.notna(), a].corr(resid[rows & resid.notna()]), 3)})
    chk = pd.DataFrame(chk)
    # store-finder growth against the companies' own reported store counts (collected in the store-count study)
    rep = pd.concat([pd.read_csv(f) for f in sorted(F.STORE.glob("reported_*.csv"))])
    name2t = {c: t for t, row in COMPANIES.items() for c in row[2] if len(row[2]) == 1}
    rep["company"] = rep["company"].map(name2t)
    rep = rep.dropna(subset=["company"]).sort_values(["company", "period_end"]).reset_index(drop=True)
    rep["pe"] = pd.to_datetime(rep["period_end"])
    rep["rep_yoy"] = np.nan
    for c, g in rep.groupby("company"):
        s = g.set_index("pe")["reported_count"]
        for i, d0 in zip(g.index, g["pe"]):
            old = s[(s.index >= d0 - pd.Timedelta(days=380)) & (s.index <= d0 - pd.Timedelta(days=350))]
            if len(old):
                rep.at[i, "rep_yoy"] = 100 * (s[d0] / old.iloc[-1] - 1)
    j = pd.merge_asof(p.assign(pe=pd.to_datetime(p["period_end"]), lvl_store=L["store"], pre=in_pre).sort_values("pe"),
                      rep[["company", "pe", "rep_yoy"]].sort_values("pe"), on="pe", by="company", tolerance=pd.Timedelta(days=10), direction="nearest")
    j = j[j["pre"] & j["lvl_store"].notna() & j["rep_yoy"].notna()]
    store_vs_reported = (len(j), round(j["lvl_store"].corr(j["rep_yoy"]), 3), round(float((j["lvl_store"] - j["rep_yoy"]).abs().median()), 2))
    chk["store_growth_vs_reported_store_growth"] = ""
    chk.loc[chk["input"] == "store", "store_growth_vs_reported_store_growth"] = f"corr {store_vs_reported[1]} on {store_vs_reported[0]} rows; median gap {store_vs_reported[2]} points"
    chk["sees_the_company"] = (chk["corr_change_vs_change_in_growth"] > SEE_BAR) | (chk["median_company_corr_changes"] > SEE_BAR)
    chk.to_csv(HERE / "alt_checks.csv", index=False)
    print("\nAlternative inputs against revenue growth (rows before the holdout)")
    print(chk.T.to_string())
    kept = [a for a in F.ALT if bool(chk.set_index("input").at[a, "sees_the_company"])]
    print("inputs kept for the models:", kept, "; dropped as seeing nothing:", [a for a in F.ALT if a not in kept])

    # ---- the forecasters (the full list is fixed here; alternative inputs that see nothing are left out)
    lin, tree = dh.linear_models(), dh.tree_models()
    Dx = pd.concat([D, dum], axis=1)
    Dx["store+census"] = D["store"] + D["census"]
    specs = {}        # name -> (columns, model factory, min training quarters, uses alternative data, panel)

    def add(name, cols, mk, mt, alt, panel="long"):
        specs[name] = (cols, mk, mt, alt, panel)
    add("no-fit: last growth + change in Census category growth", ["census"], dh.no_fit, 1, False)
    add("conventional ridge", CONV, lin["ridge"], MT_LONG, False)
    add("conventional lasso", CONV, lin["lasso"], MT_LONG, False)
    for k, mk in tree.items():
        add(f"conventional {k}", CONV + list(dum), mk, MT_LONG, False)
    long_alt = [a for a in kept if a != "store"]
    for a in long_alt:
        mt = MT_LONG if a == "wiki" else MT_SHORT
        add(f"{a} alone (one slope)", [a], dh.ols, mt, True)
        add(f"conventional + {a} ridge", CONV + [a], lin["ridge"], mt, True)
    if len(long_alt) > 1:
        add("conventional + " + " + ".join(long_alt) + " ridge", CONV + long_alt, lin["ridge"], MT_SHORT, True)
        add("conventional + " + " + ".join(long_alt) + " lasso", CONV + long_alt, lin["lasso"], MT_SHORT, True)
    if "wiki" in kept:
        for k, mk in tree.items():
            add(f"conventional + wiki {k}", CONV + ["wiki"] + list(dum), mk, MT_LONG, True)
    if "store" in kept:
        add("store no-fit: last growth + change in store-count growth", ["store"], dh.no_fit, 1, True, "short")
        add("store no-fit: plus change in Census category growth", ["store+census"], dh.no_fit, 1, True, "short")
        add("conventional + store ridge", CONV + ["store"], lin["ridge"], MT_SHORT, True, "short")
        add("conventional + store + " + " + ".join(long_alt) + " ridge", CONV + ["store"] + long_alt, lin["ridge"], MT_SHORT, True, "short")
        add("conventional + store forest", CONV + ["store"] + list(dum), tree["forest"], MT_SHORT, True, "short")

    RAW, RAWX, imps = {}, {}, {}
    for n, (cols, mk, mt, alt, panel) in specs.items():
        imps[n] = []
        RAW[n] = dh.walk_forward(y, Dx[cols], base, per, test_all, mk, min_train_periods=mt, keep_importance=imps[n])
        RAWX[n] = dh.walk_forward(y, Dx[cols], base, per, test_ex, mk, train_mask=notcov, min_train_periods=mt)

    def miss(f, rows):
        r = rows & f.notna() & actual.notna()
        return float((f[r] - actual[r]).abs().mean()) if r.any() else np.nan
    in_pre_ex = in_pre & notcov

    def rel(n, A=None, B=None):
        """How a forecaster is ranked before the holdout: its miss as a share of the simple forecast's,
        averaged over (a) all quarters before the holdout and (b) those outside 2020-23, refitted without
        them. The 2020-23 swings are five times larger, so a plain average miss would rank on those alone."""
        a, b = (A or RAW)[n], (B or RAWX)[n]
        return 0.5 * miss(a, in_pre) / miss(naive, in_pre & a.notna()) + 0.5 * miss(b, in_pre_ex) / miss(naive, in_pre_ex & b.notna())
    conv_names = [n for n, s in specs.items() if not s[3]]
    conv_best_fit = min([n for n in conv_names if "no-fit" not in n], key=rel)
    # where an alternative input is missing for a row, the forecaster falls back on the best conventional model,
    # so every forecaster is scored on the same rows
    FC = {n: (RAW[n] if not specs[n][3] else RAW[n].where(RAW[n].notna(), RAW[conv_best_fit])) for n in specs}
    FX = {n: (RAWX[n] if not specs[n][3] else RAWX[n].where(RAWX[n].notna(), RAWX[conv_best_fit])) for n in specs}
    # simple average of the best linear and the best tree model (chosen before the holdout)
    is_tree = lambda n: any(n.endswith(" " + k) for k in tree)       # noqa: E731
    fitted = [n for n in specs if "no-fit" not in n and specs[n][4] == "long"]
    best_lin = min([n for n in fitted if not is_tree(n)], key=lambda n: rel(n, FC, FX))
    best_tree = min([n for n in fitted if is_tree(n)], key=lambda n: rel(n, FC, FX))
    avg_name = "average of best linear and best tree"
    FC[avg_name], FX[avg_name] = (FC[best_lin] + FC[best_tree]) / 2, (FX[best_lin] + FX[best_tree]) / 2
    avg_alt = specs[best_lin][3] or specs[best_tree][3]
    # per company: the web-attention signal on its own (Stage 1 "solo"), stitched into one series
    n_solo = 0
    if "wiki" in kept:
        parts, partsx = [], []
        for c in companies:
            rows = co == c
            if (rows & D["wiki"].notna() & ok).sum() >= 16:
                parts.append(dh.walk_forward(y, D[["wiki"]].where(rows), base, per, test_all, dh.ols, min_train_periods=12))
                partsx.append(dh.walk_forward(y, D[["wiki"]].where(rows), base, per, test_ex, dh.ols, train_mask=notcov, min_train_periods=12))
                n_solo += 1
        if parts:
            RAW["by company: wiki alone"] = pd.concat(parts, axis=1).bfill(axis=1).iloc[:, 0]
            RAWX["by company: wiki alone"] = pd.concat(partsx, axis=1).bfill(axis=1).iloc[:, 0]

    alt_names = [n for n, s in specs.items() if s[3] and s[4] == "long"] + ([avg_name] if avg_alt else [])
    conv_pool = conv_names + ([] if avg_alt else [avg_name])
    alt_named = min(alt_names, key=lambda n: rel(n, FC, FX)) if alt_names else None
    conv_named = min(conv_pool, key=lambda n: rel(n, FC, FX))
    store_named = "store no-fit: last growth + change in store-count growth" if "store" in kept else None
    n_versions = len(specs) + 1 + n_solo
    dh.frozen_choices(
        target="change in year-on-year revenue growth from the previous quarter (points); simple forecast = " + nname,
        tested=f"{test_all[0]} to {test_all[-1]} (calendar quarters), holdout {hold[0]} to {hold[-1]}",
        alternative_inputs_kept=f"{kept} (dropped as seeing nothing: {[a for a in F.ALT if a not in kept]})",
        named_alternative_forecaster=f"{alt_named} (miss before holdout {miss(FC[alt_named], in_pre):.3f}; outside 2020-23 {miss(FX[alt_named], in_pre_ex):.3f})" if alt_named else "none: no alternative input passed the check",
        named_conventional_forecaster=f"{conv_named} (miss before holdout {miss(FC[conv_named], in_pre):.3f}; outside 2020-23 {miss(FX[conv_named], in_pre_ex):.3f}; "
                                      f"simple forecast {miss(naive, in_pre & FC[conv_named].notna()):.3f} and {miss(naive, in_pre_ex & FX[conv_named].notna()):.3f})",
        how_named="lowest miss relative to the simple forecast, averaged over all quarters before the holdout and those outside 2020-23 (refitted)",
        store_count_forecaster_short_panel=f"{store_named} (fixed by default: fewer than 12 tested quarters before the holdout; information only)",
        average_model=f"{best_lin} + {best_tree}",
        settings="ridge/lasso shrinkage searched inside each training window; tree depth 2; forest 200 trees depth 3; boosting 50 trees depth 2 rate 0.05; "
                 f"pooled models need {MT_LONG} earlier calendar quarters ({MT_SHORT} for inputs that start late)",
        versions=f"{len(specs)} pooled forecasters + 1 average + {n_solo} per-company wiki fits = {n_versions} (each also refitted without 2020-23)")

    # ---- scoring
    def mask(ps):
        return per.isin(ps) & ok & actual.notna()
    eras = {"all tested": mask(test_all), "before holdout": mask(pre), "2019": mask([t for t in test_all if t[:4] == "2019"]),
            "2020-2023": mask([t for t in test_all if t[:4] in dh.COVID]),
            "2024-2026": mask([t for t in test_all if t[:4] >= "2024"]), "holdout": mask(hold)}
    eras_ex = {"without 2020-23 (refitted)": mask(test_ex), "without 2020-23, before holdout": mask([t for t in test_ex if t in pre])}
    if not dh.SHOW_HOLDOUT:
        eras = {k: v for k, v in eras.items() if k in ("before holdout", "2019", "2020-2023")}
        eras["2024 Q1-Q3"] = mask([t for t in pre if t[:4] == "2024"])
        eras_ex = {"without 2020-23, before holdout": eras_ex["without 2020-23, before holdout"]}
    simple = {"simple: same growth as last quarter": p["prev_growth"], "simple: same growth as a year ago": p["year_ago_growth"]}
    longs = [n for n in FC if n not in specs or specs[n][4] == "long"]
    S = pd.concat([dh.summarise({**simple, **{n: FC[n] for n in longs}}, actual, naive, eras, co),
                   dh.summarise({**simple, **{n: FX[n] for n in longs}}, actual, naive, eras_ex, co)])
    S["rows"] = "all (falls back on the conventional model where its input is missing)"
    # on only the rows where the forecaster's own inputs exist, next to the conventional model on the same rows
    R = []
    for n in [k for k in RAW if k not in specs or specs[k][3]]:
        for store_, era_set in ((RAW, eras), (RAWX, eras_ex)):
            for era, em in era_set.items():
                rows = em & store_[n].notna() & store_[conv_best_fit].notna()
                a, c = dh.score(store_[n], actual, naive, rows), dh.score(store_[conv_best_fit], actual, naive, rows)
                if a:
                    R.append({"forecaster": n, "era": era, "group": "ALL", **a, "rows": "own rows only",
                              "conv_wins_same_rows": c["wins"], "conv_miss_same_rows": c["avg_miss"], "conv_direction_same_rows": c["direction"],
                              "head_to_head_closer_than_conv": int(((store_[n] - actual).abs() < (store_[conv_best_fit] - actual).abs())[rows].sum())})
    R = pd.DataFrame(R)
    S["named"] = S["forecaster"].map({alt_named: "alternative", conv_named: "conventional"}).fillna("")
    pd.concat([S, R]).to_csv(HERE / "summary.csv", index=False)

    order = [*eras, *eras_ex]
    print("\nALL COMPANIES, every tested row: wins/rows, average miss (points of growth), direction")
    print(dh.wide(S, "ALL", order).to_string())
    print("\nForecasters with alternative data on the rows where that data exists, against the best conventional fit"
          f" ({conv_best_fit}) on the same rows")
    print(R[["forecaster", "era", "n", "wins", "avg_miss", "conv_wins_same_rows", "conv_miss_same_rows", "direction", "conv_direction_same_rows",
             "head_to_head_closer_than_conv"]].to_string(index=False))
    key = [k for k in dict.fromkeys(["simple: same growth as last quarter", "simple: same growth as a year ago", conv_named, alt_named, store_named]) if k]
    print("\nBig-move quarters (top third by size of the actual change in growth), ALL companies")
    bm = S[(S["group"] == "ALL") & S["forecaster"].isin(key)]
    print(bm[["forecaster", "era", "big_n", "big_wins", "big_miss", "big_miss_simple", "big_direction"]].to_string(index=False))

    # ---- per company: the two named forecasters, and a verdict from fixed rules
    rng = np.random.default_rng(0)

    def verdict(a, x, h):
        if a is None or a["n"] < 12:
            return "promising but too few quarters to trust" if a and a["avg_miss"] < a["avg_miss_simple"] else "not testable" if a is None else "skip"
        better = a["avg_miss"] < a["avg_miss_simple"] and (x is None or x["avg_miss"] < x["avg_miss_simple"])
        reliable = a["win_share"] >= 0.7 and (x is None or x["win_share"] >= 0.7)
        hold_ok = h is not None and h["wins"] >= 0.625 * h["n"] and h["avg_miss"] < h["avg_miss_simple"]
        if better and reliable and hold_ok:
            return "worth building"
        return "build with caution" if better else "skip"

    V, exp_chance = [], {}
    era_all = eras["all tested"] if dh.SHOW_HOLDOUT else eras["before holdout"]
    era_x = eras_ex[list(eras_ex)[0]]
    for which, n in (("alternative", alt_named), ("conventional", conv_named)):
        if n is None:
            continue
        exp_chance[which] = [0.0, 0.0]
        fam = dh.score(FC[n], actual, naive, era_all)
        for c in companies:
            g = co == c
            a = dh.score(FC[n], actual, naive, era_all & g)
            x = dh.score(FX[n], actual, naive, era_x & g)
            h = dh.score(FC[n], actual, naive, eras["holdout"] & g) if "holdout" in eras else None
            if dh.SHOW_HOLDOUT and a and a["n"] >= 12:
                # chance of clearing the three win-count bars if every quarter were a coin toss / as good as the family average
                isx = (era_x & g & FX[n].notna())[era_all & g & FC[n].notna()].values
                ish = (eras["holdout"] & g)[era_all & g & FC[n].notna()].values
                for k, pr in enumerate((0.5, fam["win_share"])):
                    w = rng.random((20000, a["n"])) < pr
                    clear = (w.mean(1) >= 0.7) & ((w[:, isx].mean(1) >= 0.7) if isx.any() else True) & ((w[:, ish].sum(1) >= 0.625 * ish.sum()) if ish.any() else False)
                    exp_chance[which][k] += clear.mean()
            V.append({"named": which, "forecaster": n, "company": c, "name": COMPANIES[c][0],
                      "tested": a["n"] if a else 0, "wins": a["wins"] if a else 0, "miss": a["avg_miss"] if a else np.nan,
                      "miss_simple": a["avg_miss_simple"] if a else np.nan, "direction": a["direction"] if a else np.nan,
                      "ex_n": x["n"] if x else 0, "ex_wins": x["wins"] if x else 0, "ex_miss": x["avg_miss"] if x else np.nan,
                      "ex_miss_simple": x["avg_miss_simple"] if x else np.nan,
                      "hold_n": h["n"] if h else 0, "hold_wins": h["wins"] if h else 0, "hold_miss": h["avg_miss"] if h else np.nan,
                      "hold_miss_simple": h["avg_miss_simple"] if h else np.nan,
                      "verdict": verdict(a, x, h) if dh.SHOW_HOLDOUT else "(holdout hidden)"})
    V = pd.DataFrame(V)
    V.to_csv(HERE / "verdicts.csv", index=False)
    print("\nPer company")
    print(V.drop(columns=["forecaster", "name"]).to_string(index=False))
    if dh.SHOW_HOLDOUT:
        for which in exp_chance:
            v = V[V["named"] == which]
            print(f"{which}: verdicts {v['verdict'].value_counts().to_dict()}; companies expected to clear the three win-count bars "
                  f"if every quarter were a coin toss: {exp_chance[which][0]:.2f}; if every company were only as good as the family average: {exp_chance[which][1]:.2f}")

    out = pd.concat([p[["company", "period_end", "bucket", "release_date", "yoy_growth_pct", "prev_growth"]], pd.DataFrame({k: FC[k] for k in key if k in FC})], axis=1)
    out[per.isin(test_all if dh.SHOW_HOLDOUT else pre)].round(2).to_csv(HERE / "forecasts.csv", index=False)

    # ---- which inputs the models used
    rec = []
    for n, lst in imps.items():
        lst = [v for t, v in lst if (dh.SHOW_HOLDOUT or t in pre) and v]
        if lst:
            rec.append({"model": n, **pd.DataFrame(lst).mean().round(3).to_dict()})
    imp = pd.DataFrame(rec)
    imp.to_csv(HERE / "importance.csv", index=False)
    print("\nShare of each model's weight by input (average over training windows)")
    print(imp.to_string(index=False))

    # ---- timeline: the named forecasts as they stood 60, 30, 14 and 3 days before each release
    tl = []

    def refit(n, Dh):
        if n == avg_name:
            return (refit(best_lin, Dh) + refit(best_tree, Dh)) / 2
        cols, mk, mt, alt, panel = specs[n]
        f = dh.walk_forward(y, Dx[cols], base, per, test_all, mk, min_train_periods=mt, X_pred=Dh[cols])
        if alt:
            f = f.where(f.notna(), refit(conv_best_fit, Dh))
        return f.where(f.notna() | ~per.isin(test_all), base)          # nothing known yet: last quarter's growth

    for hdays in (60, 30, 14, 3):
        _, Dh = F.build(p, src, days_before=hdays)
        Dh = pd.concat([Dh, dum], axis=1)
        Dh["store+census"] = Dh["store"] + Dh["census"]
        for n in [k for k in (conv_named, alt_named, store_named) if k]:
            f = refit(n, Dh) if n != store_named else dh.walk_forward(y, Dx[specs[n][0]], base, per, test_all, specs[n][1], min_train_periods=1, X_pred=Dh[specs[n][0]])
            for era in [e for e in ("before holdout", "holdout", "all tested") if e in eras]:
                rows = eras[era] & (RAW[n].notna() if n == store_named else FC[n].notna())
                sc = dh.score(f, actual, naive, rows)
                if sc:
                    tl.append({"days_before_release": hdays, "forecaster": n, "era": era, **sc})
    for n in [k for k in (conv_named, alt_named, store_named) if k]:
        for era in [e for e in ("before holdout", "holdout", "all tested") if e in eras]:
            sc = dh.score(RAW[n] if n == store_named else FC[n], actual, naive, eras[era])
            tl.append({"days_before_release": 1, "forecaster": n, "era": era, **sc})
    tl = pd.DataFrame(tl)
    tl.to_csv(HERE / "timeline.csv", index=False)
    print("\nTimeline: forecast as it stood N days before the release (1 = everything public the day before)")
    print(tl[["days_before_release", "forecaster", "era", "n", "wins", "avg_miss", "avg_miss_simple", "direction"]].to_string(index=False))


if __name__ == "__main__":
    main()
