"""PBF Energy deep test: Stages 2 (combinations), 3 (machine learning), 4 (table).

Reads data/ (EIA files, Valero releases), regional.csv (PBF's reported margins
and throughput, from build_reported.py) and writes features.csv,
deep_summary.csv, deep_forecasts.csv and deep_importance.csv.

Run:  .venv/Scripts/python -I studies/c_pbf_energy/deep_analyse.py
      add --no-holdout to hide the last eight quarters (used while developing,
      so that no choice was made after seeing them).

Every forecast for a quarter is fitted only on earlier quarters.
"""
import html
import json
import pathlib
import re
import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LassoCV, RidgeCV
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.tree import DecisionTreeRegressor

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
REGIONS = ["east", "midcon", "gulf", "west"]
MIN_TRAIN = 16        # quarters of history before the first forecast
HOLDOUT = 8           # last eight quarters, scored once
PER_INPUT = 8         # at most one input per eight training quarters
SHOW_HOLDOUT = "--no-holdout" not in sys.argv
COVID = ["2020", "2021", "2022", "2023"]
SIGNALS = ["crack", "gas", "dist", "bw", "heavy", "natgas", "util", "stocks",
           "cracklag", "valero"]
PLAIN = {
    "crack": "blended crack spread, weighted by PBF's regions",
    "gas": "gasoline-only crack",
    "dist": "diesel-only crack",
    "bw": "Brent minus WTI crude",
    "heavy": "Brent minus refiners' imported crude cost (heavy/sour discount)",
    "natgas": "Henry Hub natural gas price",
    "util": "regional refinery utilisation",
    "stocks": "US gasoline + diesel stocks vs a year earlier",
    "cracklag": "blended crack, shifted one month earlier",
    "valero": "Valero's refining margin per barrel (when released before PBF's)",
    "prev_dm": "PBF's own margin change last quarter",
    "prev_m": "PBF's own margin last quarter",
    "prev_capture": "PBF's capture rate last quarter (margin / crack)",
}


# ---------------------------------------------------------------- data
def eia(sid, freq="d"):
    d = pd.read_excel(DATA / f"{sid}{freq}.xls", sheet_name="Data 1", skiprows=2)
    d.columns = ["date", "v"]
    return d.dropna().set_index("date")["v"]


def qmean(s):
    q = s.resample("QE").mean()
    q.index = q.index.strftime("%Y-%m-%d")
    return q


def valero():
    """Valero's refining margin per barrel, first value in the table row
    (current quarter), with the 8-K filing date."""
    idx = json.loads((DATA / "valero_release_index.json").read_text())
    pat = re.compile(r"(?:Throughput margin per barrel|Refining margin per barrel of throughput)"
                     r"\s*(?:\([a-z]\)\s*)*\$\s*(\(?)\s*([\d,]+\.\d+)")
    rows = {}
    for r in idx:
        t = (DATA / "valero_releases" / r["file"]).read_text(encoding="utf-8", errors="ignore")
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " "))
        m = pat.search(t)
        if not m:
            continue
        fd = pd.Timestamp(r["filing_date"])
        pe = (fd - pd.offsets.QuarterEnd(1)).strftime("%Y-%m-%d")
        v = float(m.group(2).replace(",", "")) * (-1 if m.group(1) else 1)
        if pe not in rows:
            rows[pe] = {"valero_margin": v, "valero_date": r["filing_date"], "valero_url": r["url"]}
    return pd.DataFrame.from_dict(rows, orient="index")


def build():
    rep = pd.read_csv(HERE / "regional.csv").set_index("period_end")
    rep = rep[rep.index >= "2014-12-31"]
    idx = rep.index
    brent, wti = eia("RBRTE"), eia("RWTC")
    g = {"east": eia("EER_EPMRU_PF4_Y35NY_DPG"), "gulf": eia("EER_EPMRU_PF4_RGC_DPG"),
         "west": eia("EER_EPMRR_PF4_Y05LA_DPG")}
    d = {"east": eia("EER_EPD2DXL0_PF4_Y35NY_DPG"), "gulf": eia("EER_EPD2DXL0_PF4_RGC_DPG"),
         "west": eia("EER_EPD2DC_PF4_Y05LA_DPG")}
    g["midcon"], d["midcon"] = g["gulf"], d["gulf"]
    crude = {"east": brent, "midcon": wti, "gulf": brent, "west": brent}
    gshare = {"east": 0.5, "midcon": 0.5, "gulf": 0.5, "west": 2 / 3}   # as in Stage 1
    daily = {}
    for r in REGIONS:
        daily[f"gas_{r}"] = 42 * g[r] - crude[r]
        daily[f"dist_{r}"] = 42 * d[r] - crude[r]
        daily[f"crack_{r}"] = gshare[r] * daily[f"gas_{r}"] + (1 - gshare[r]) * daily[f"dist_{r}"]
    daily = pd.DataFrame(daily)
    last_price_day = daily.dropna().index.max()
    q = qmean(daily).reindex(idx)
    lagged = daily.copy()
    lagged.index = lagged.index + pd.DateOffset(months=1)     # one-month lag
    ql = qmean(lagged[[f"crack_{r}" for r in REGIONS]]).reindex(idx)
    util = pd.DataFrame({r: qmean(eia(f"W_NA_YUP_R{p}0_PER", "w"))
                         for r, p in zip(REGIONS, "1235")}).reindex(idx)

    # weights: PBF's throughput by region in the previous quarter
    bpd = rep[[f"bpd_{r}" for r in REGIONS]].fillna(0)
    bpd.columns = REGIONS
    w = bpd.shift(1)
    w = w.div(w.sum(axis=1), axis=0)
    ok = w.notna().all(axis=1)

    def weighted(frame, prefix):
        f = frame[[f"{prefix}{r}" for r in REGIONS]].copy()
        f.columns = REGIONS
        lvl = (f * w).sum(axis=1).where(ok)
        chg = (f.diff() * w).sum(axis=1, min_count=1).where(ok)   # same weights both quarters
        return lvl, chg

    L, D = pd.DataFrame(index=idx), pd.DataFrame(index=idx)
    for name, frame, prefix in [("crack", q, "crack_"), ("gas", q, "gas_"), ("dist", q, "dist_"),
                                ("cracklag", ql, "crack_"), ("util", util, "")]:
        L[name], D[name] = weighted(frame, prefix)
    plain_avg = q[[f"crack_{r}" for r in REGIONS]].mean(axis=1)

    L["bw"] = qmean(brent - wti).reindex(idx)
    L["natgas"] = qmean(eia("RNGWHHD")).reindex(idx)
    # heavy/sour discount: Brent minus refiners' imported crude cost, monthly,
    # averaged over the three months ending one month before quarter end
    # (the last month of the quarter is published after PBF reports)
    rac = eia("R1300____3", "m")
    rac.index = rac.index.to_period("M")
    bm = brent.resample("ME").mean()
    bm.index = bm.index.to_period("M")
    h = (bm - rac).rolling(3).mean()
    L["heavy"] = [h.get(pd.Period(p, "M") - 1, np.nan) for p in idx]
    # stocks: US gasoline + distillate, last weekly reading in the quarter, % vs a year earlier
    st = (eia("WGTSTUS1", "w") + eia("WDISTUS1", "w")).dropna()
    sq = st.resample("QE").last()
    yoy = (sq / sq.shift(4) - 1) * 100
    yoy.index = yoy.index.strftime("%Y-%m-%d")
    L["stocks"] = yoy.reindex(idx)
    for c in ["bw", "natgas", "heavy", "stocks"]:
        D[c] = L[c].diff()

    # peer: Valero, only where its release came before PBF's
    v = valero().reindex(idx)
    early = pd.to_datetime(v["valero_date"]) < pd.to_datetime(rep["release_date"])
    vm = v["valero_margin"]
    L["valero"] = vm.where(early)
    D["valero"] = vm.diff().where(early)

    # PBF's own earlier disclosure
    m = rep["grm_total"]
    L["prev_m"] = m.shift(1)
    L["prev_capture"] = (m / L["crack"]).shift(1)
    D["prev_dm"] = m.diff().shift(1)
    D["prev_capture"] = L["prev_capture"]

    info = pd.DataFrame({"release_date": rep["release_date"], "valero_date": v["valero_date"],
                         "valero_margin_as_reported": vm, "valero_before_pbf": early,
                         "crack_plain_avg": plain_avg})
    return m, L, D, info, last_price_day


def public_dates(idx, info):
    """Date each group of inputs became public (rule-based unless marked recorded)."""
    out = pd.DataFrame(index=idx)
    qe = pd.to_datetime(idx)
    out["public_daily_prices"] = (qe + pd.Timedelta(days=3)).strftime("%Y-%m-%d")   # EIA file lag seen: 3 days
    # weekly report: week ending Friday is published the next Wednesday
    out["public_weekly_report"] = [(d - pd.Timedelta(days=(d.weekday() - 4) % 7) + pd.Timedelta(days=5)
                                    ).strftime("%Y-%m-%d") for d in qe]
    # imported crude cost, month before quarter end: about 51 days after that month ends
    out["public_import_cost"] = ((qe - pd.offsets.MonthEnd(1)) + pd.Timedelta(days=51)).strftime("%Y-%m-%d")
    out["public_own_last_quarter"] = info["release_date"].shift(1)                   # recorded
    out["public_valero"] = info["valero_date"]                                        # recorded
    out["pbf_release"] = info["release_date"]                                         # recorded
    return out


# ---------------------------------------------------------------- forecasting
def ols_walk(y, X, base, test_idx, train_mask):
    """Linear model on a few inputs, fitted on earlier quarters only. Rows with a
    missing input fall back on the first input alone (the solo crack)."""
    out = pd.Series(np.nan, index=test_idx)
    for t in test_idx:
        tr = train_mask & (y.index < t) & y.notna() & X.iloc[:, 0].notna()
        cols = list(X.columns)
        if X.loc[t].isna().any():
            cols = cols[:1]
        tr = tr & X[cols].notna().all(axis=1)
        A = np.column_stack([np.ones(tr.sum()), X.loc[tr, cols].values])
        beta = np.linalg.lstsq(A, y[tr].values, rcond=None)[0]
        out[t] = base[t] + beta[0] + X.loc[t, cols].values @ beta[1:]
    return out


def make_models():
    kf = KFold(5)
    return {
        "ridge": lambda: RidgeCV(alphas=np.logspace(-2, 3, 20)),
        "lasso": lambda: LassoCV(cv=kf, alphas=30, max_iter=20000),
        "tree": lambda: GridSearchCV(DecisionTreeRegressor(min_samples_leaf=3, random_state=0),
                                     {"max_depth": [2, 3]}, cv=kf, scoring="neg_mean_absolute_error"),
        "forest": lambda: GridSearchCV(RandomForestRegressor(n_estimators=200, min_samples_leaf=2, random_state=0),
                                       {"max_depth": [2, 3]}, cv=kf, scoring="neg_mean_absolute_error"),
        "boost": lambda: GridSearchCV(GradientBoostingRegressor(max_depth=2, learning_rate=0.1, subsample=1.0,
                                                                random_state=0),
                                      {"n_estimators": [20, 50, 100]}, cv=kf,
                                      scoring="neg_mean_absolute_error"),
    }


def ml_walk(y, X, base, test_idx, train_mask, anchor):
    """All inputs, five models, walk-forward. Inside each training window:
    missing peer values are filled from the crack, the inputs are cut to the
    n/8 most correlated with the target, inputs are standardised, and each
    model's settings are chosen by five-fold checks on the window alone."""
    models = make_models()
    preds = {k: pd.Series(np.nan, index=test_idx) for k in models}
    used = []
    for t in test_idx:
        tr = train_mask & (y.index < t) & y.notna() & X[anchor].notna()
        Xt, yt = X[tr].copy(), y[tr]
        xrow = X.loc[[t]].copy()
        for c in X.columns:                       # fill gaps using the training window only
            if Xt[c].isna().any() or xrow[c].isna().any():
                okc = Xt[c].notna()
                if okc.sum() >= 4:
                    b, a = np.polyfit(Xt.loc[okc, anchor], Xt.loc[okc, c], 1)
                    Xt.loc[~okc, c] = a + b * Xt.loc[~okc, anchor]
                    if xrow[c].isna().any():
                        xrow[c] = a + b * xrow[anchor]
                else:
                    Xt[c] = 0.0
                    xrow[c] = 0.0
        k = max(1, len(yt) // PER_INPUT)
        corr = Xt.apply(lambda col: abs(np.corrcoef(col, yt)[0, 1]) if col.std() > 0 else 0.0)
        keep = list(corr.sort_values(ascending=False).index[:k])
        mu, sd = Xt[keep].mean(), Xt[keep].std().replace(0, 1)
        A, a_t = ((Xt[keep] - mu) / sd).values, ((xrow[keep] - mu) / sd).values
        row = {"q": t, "n_train": len(yt), "kept": keep}
        for name, mk in models.items():
            mdl = mk().fit(A, yt.values)
            preds[name][t] = base[t] + mdl.predict(a_t)[0]
            est = getattr(mdl, "best_estimator_", mdl)
            imp = np.abs(est.coef_) if hasattr(est, "coef_") else est.feature_importances_
            imp = imp / imp.sum() if imp.sum() > 0 else imp
            row[name] = dict(zip(keep, imp))
        used.append(row)
    return preds, used


def score(f, actual, naive, quarters):
    q = [x for x in quarters if x in f.index and not np.isnan(f[x])]
    if not q:
        return None
    ef, en = (f[q] - actual[q]).abs(), (naive[q] - actual[q]).abs()
    return {"quarters": len(q), "wins": int((ef < en).sum()), "win_share": round(float((ef < en).mean()), 2),
            "avg_miss": round(float(ef.mean()), 2), "avg_miss_simple": round(float(en.mean()), 2)}


# ---------------------------------------------------------------- main
def main():
    m, L, D, info, last_price_day = build()
    idx = m.index
    feats = pd.concat([m.rename("grm_total"), m.diff().rename("d_grm_total"),
                       L.add_prefix("lvl_"), D.add_prefix("chg_"),
                       info[["valero_margin_as_reported", "valero_before_pbf"]],
                       public_dates(idx, info)], axis=1)
    feats.round(3).to_csv(HERE / "features.csv")

    dm = m.diff()
    prev = m.shift(1)
    zero = pd.Series(0.0, index=idx)
    usable = idx[D["crack"].notna() & dm.notna()]
    test_all = list(usable[MIN_TRAIN:])
    hold = test_all[-HOLDOUT:]
    pre = test_all[:-HOLDOUT]
    not_covid = pd.Series(~idx.str[:4].isin(COVID), index=idx)
    everything = pd.Series(True, index=idx)
    test_ex = [t for t in test_all if not_covid[t]]
    print(f"EIA prices to {last_price_day.date()}; quarters with data {usable[0]}..{usable[-1]} ({len(usable)})")
    print(f"tested {test_all[0]}..{test_all[-1]} ({len(test_all)}); holdout {hold[0]}..{hold[-1]}")
    vd = (pd.to_datetime(info["release_date"]) - pd.to_datetime(info["valero_date"])).dt.days
    print("Valero release before PBF's:", int(info["valero_before_pbf"].sum()), "of",
          int(info["valero_date"].notna().sum()), "quarters; days earlier: median", vd.median(),
          "min", vd.min(), "max", vd.max())
    print("PBF release, days after quarter end: median",
          (pd.to_datetime(info["release_date"]) - pd.to_datetime(idx)).dt.days.median())

    # simple forecasts
    naive_last, naive_year = prev, m.shift(4)
    e_last = (naive_last - m).abs()[test_all].mean()
    e_year = (naive_year - m).abs()[test_all].mean()
    naive = naive_last if e_last <= e_year else naive_year
    print(f"simple forecasts on the tested quarters: same as last quarter {e_last:.2f}, same as a year ago {e_year:.2f}"
          f" -> harder one: {'last quarter' if e_last <= e_year else 'year ago'}")

    combos = {
        "solo: weighted crack": ["crack"],
        "C1 product split (gasoline, diesel cracks)": ["gas", "dist"],
        "C2 crude discounts (crack, Brent-WTI, heavy)": ["crack", "bw", "heavy"],
        "C3 energy cost (crack, natural gas)": ["crack", "natgas"],
        "C4 activity (crack, utilisation, stocks)": ["crack", "util", "stocks"],
        "C5 own disclosure (crack, last change, last capture)": ["crack", "prev_dm", "prev_capture"],
        "C6 peer (crack, Valero)": ["crack", "valero"],
        "C7 timing (crack, crack one month earlier)": ["crack", "cracklag"],
    }
    F, Fex = {}, {}      # forecasts fitted on all earlier quarters / fitted without 2020-23
    for name, cols in combos.items():
        F[name] = ols_walk(dm, D[cols], prev, test_all, everything)
        Fex[name] = ols_walk(dm, D[cols], prev, test_ex, not_covid)
    # plain (unweighted) average crack from Stage 1, for reference
    dplain = info["crack_plain_avg"].diff().to_frame("plain")
    F["solo: plain-average crack"] = ols_walk(dm, dplain, prev, test_all, everything)
    Fex["solo: plain-average crack"] = ols_walk(dm, dplain, prev, test_ex, not_covid)

    # Stage 3, two targets: the change (inputs as changes) and the level (inputs as levels)
    XD = D[SIGNALS + ["prev_dm", "prev_capture"]]
    XL = L[SIGNALS + ["prev_m", "prev_capture"]]
    used = {}
    for tgt, y, X, base in [("change", dm, XD, prev), ("level", m, XL, zero)]:
        p, used[tgt] = ml_walk(y, X, base, test_all, everything, "crack")
        pex, _ = ml_walk(y, X, base, test_ex, not_covid, "crack")
        for k in p:
            F[f"ML {k} ({tgt})"], Fex[f"ML {k} ({tgt})"] = p[k], pex[k]

    # choices frozen on the quarters before the holdout
    def miss(name, quarters):
        return (F[name] - m).abs()[quarters].mean()
    tgt_miss = {t: np.mean([miss(f"ML {k} ({t})", pre) for k in make_models()]) for t in ("change", "level")}
    target = min(tgt_miss, key=tgt_miss.get)
    best_lin = min(["ridge", "lasso"], key=lambda k: miss(f"ML {k} ({target})", pre))
    best_tree = min(["tree", "forest", "boost"], key=lambda k: miss(f"ML {k} ({target})", pre))
    avg_name = f"ML average of {best_lin} and {best_tree} ({target})"
    for store in (F, Fex):
        store[avg_name] = (store[f"ML {best_lin} ({target})"] + store[f"ML {best_tree} ({target})"]) / 2
    nominated = min(F, key=lambda k: miss(k, pre))
    print("\nFrozen before the holdout (using", pre[0], "to", pre[-1], "only):")
    print("  average miss across the five models, by target:", {k: round(float(v), 2) for k, v in tgt_miss.items()},
          "-> target chosen:", target)
    print("  best linear:", best_lin, "| best tree model:", best_tree)
    print("  best forecaster before the holdout:", nominated, f"(miss {miss(nominated, pre):.2f})")
    # the same choice among forecasters that do not need Valero (so keep the full lead)
    no_peer = [k for k in F if not k.startswith(("ML", "C6"))]
    nominated_long = min(no_peer, key=lambda k: miss(k, pre))
    print("  best forecaster without the peer (full lead):", nominated_long, f"(miss {miss(nominated_long, pre):.2f})")

    eras = {"all tested": test_all, "before holdout": pre, "2019": [t for t in test_all if t[:4] == "2019"],
            "2020-2023": [t for t in test_all if t[:4] in COVID],
            "2024-2026": [t for t in test_all if t[:4] >= "2024"], "holdout (last 8)": hold}
    eras_ex = {"without 2020-23 (refitted)": test_ex,
               "without 2020-23, before holdout": [t for t in test_ex if t not in hold],
               "without 2020-23, holdout": hold}
    if not SHOW_HOLDOUT:
        eras = {k: v for k, v in eras.items() if k in ("before holdout", "2019", "2020-2023")}
        eras["2024 Q1-Q3"] = [t for t in pre if t[:4] == "2024"]
        eras_ex = {"without 2020-23, before holdout": eras_ex["without 2020-23, before holdout"]}
    rows = []
    simple = {"simple: same as last quarter": naive_last, "simple: same as a year ago": naive_year}
    for name, f in {**simple, **F}.items():
        for era, qs in eras.items():
            rows.append({"forecaster": name, "era": era, **score(f, m, naive, qs)})
    for name, f in {**simple, **Fex}.items():
        for era, qs in eras_ex.items():
            rows.append({"forecaster": name, "era": era, **score(f, m, naive, qs)})
    S = pd.DataFrame(rows)
    S["chosen_before_holdout"] = S["forecaster"].eq(nominated)
    S["chosen_before_holdout_no_peer"] = S["forecaster"].eq(nominated_long)
    S.to_csv(HERE / "deep_summary.csv", index=False)

    pd.set_option("display.width", 250)
    order = [*eras, *eras_ex]
    wide_w = S.pivot(index="forecaster", columns="era", values="wins").reindex([*simple, *F])
    wide_m = S.pivot(index="forecaster", columns="era", values="avg_miss").reindex([*simple, *F])
    n = S.groupby("era")["quarters"].max()
    print("\nQuarters per era:", n.reindex(order).to_dict())
    print("\nWins against the harder simple forecast")
    print(wide_w[order].to_string())
    print("\nAverage miss, $/bbl")
    print(wide_m[order].to_string())

    out = pd.DataFrame({"actual": m, "simple_last_quarter": naive_last, **F}).loc[test_all]
    if not SHOW_HOLDOUT:
        out = out.loc[pre]
    out.round(2).to_csv(HERE / "deep_forecasts.csv")

    # which inputs the models used (chosen target, quarters shown)
    recs = [r for r in used[target] if SHOW_HOLDOUT or r["q"] in pre]
    names = list((XD if target == "change" else XL).columns)
    imp = pd.DataFrame({"input": names})
    imp["meaning"] = imp["input"].map(PLAIN)
    imp["windows_selected"] = [sum(c in r["kept"] for r in recs) for c in names]
    imp["of_windows"] = len(recs)
    for k in make_models():
        imp[f"weight_{k}"] = [round(float(np.mean([r[k].get(c, 0.0) for r in recs])), 3) for c in names]
    imp = imp.sort_values("windows_selected", ascending=False)
    imp.to_csv(HERE / "deep_importance.csv", index=False)
    print(f"\nInputs the models used (target = {target}; share of each model's weight, averaged over windows)")
    print(imp.drop(columns="meaning").to_string(index=False))
    print("inputs allowed per window: from", recs[0]["n_train"] // PER_INPUT, "to", recs[-1]["n_train"] // PER_INPUT)

    print(f"\nVersions tried in this deep test: {len(F)} forecasters, each fitted twice "
          f"(with and without 2020-23) = {2 * len(F)} runs. Stage 1 added 4 regional tests.")
    if SHOW_HOLDOUT:
        print("\nHoldout quarters, actual vs forecasts")
        cols = ["actual", "simple_last_quarter", "solo: weighted crack", nominated_long, nominated, avg_name]
        print(out.loc[hold, list(dict.fromkeys(cols))].round(2).to_string())


if __name__ == "__main__":
    main()
