"""Airbus deep test: Stages 2 (combinations), 3 (machine learning), 4 (tables).

Figure 1: quarterly revenue of the commercial aircraft segment (EUR m).
Figure 2: the segment's adjusted operating profit, EBIT Adjusted (EUR m); Stage 2 only,
          because its history has a hole (see deep_results.md).

Reads data/releases_*.csv (Stage 1), data/ebit_*.csv (transcribed for this test),
data/eurofxref-hist.zip and data/hexcel_*.json (deep_get_data.py).
Writes features.csv, deep_summary.csv, deep_forecasts.csv, deep_importance.csv.

Run:  .venv/Scripts/python -I studies/c_airbus/deep_analyse.py
      add --no-holdout to hide the last eight quarters (used while developing, so that
      no choice was made after seeing them).

Structure follows studies/c_pbf_energy/deep_analyse.py (walk-forward, scoring, summary).
Every forecast for a quarter is fitted only on earlier quarters.
"""
import json
import pathlib
import sys
import warnings
import zipfile

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LassoCV, RidgeCV
from sklearn.model_selection import KFold
from sklearn.tree import DecisionTreeRegressor

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
MIN_TRAIN = 12        # quarters of history before the first combination forecast
MIN_TRAIN_ML = 16     # ... and before the first machine-learning forecast
HOLDOUT = 8           # last eight quarters, scored once
PER_INPUT = 8         # at most one input per eight training quarters
SHOW_HOLDOUT = "--no-holdout" not in sys.argv
COVID = ["2020", "2021", "2022", "2023"]
FILE_LAG_DAYS = 9     # Airbus posts the quarter-end deliveries file 8-9 days after quarter end

# Fixed relative prices, as in Stage 1 (Airbus 2018 average list prices, A320 Family = 1)
LIST = {"a220": (81.0 + 91.5) / 2, "a320": (101.5 + 110.6 + 129.5) / 3,
        "a330": (238.5 + 264.2 + 259.9 + 296.4) / 4, "a350": (317.4 + 366.5) / 2, "a380": 445.6}
WEIGHT = {f: v / LIST["a320"] for f, v in LIST.items()}
FAMS = list(LIST)
ML_INPUTS = ["gW", "narrow", "wide", "count", "fx", "fx_lag4", "q4", "prev_resid", "resid_lag4", "hexcel"]
PLAIN = {
    "gW": "price-weighted deliveries, change on a year earlier (the solo signal)",
    "narrow": "part of that change from single-aisle aircraft (A220, A320 Family)",
    "wide": "part of that change from wide-body aircraft (A330, A350, A380)",
    "count": "plain delivery count, change on a year earlier",
    "fx": "dollars per euro, quarter average, change on a year earlier",
    "fx_lag4": "the same exchange-rate change one year before (hedges delay the effect)",
    "q4": "fourth-quarter flag",
    "prev_resid": "last quarter: revenue growth minus weighted-delivery growth",
    "resid_lag4": "same quarter last year: revenue growth minus weighted-delivery growth",
    "hexcel": "Hexcel's sales, change on a year earlier (when released before Airbus's results)",
}
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


# ---------------------------------------------------------------- data
def cumulative(files):
    rel = pd.concat(pd.read_csv(p) for p in sorted(DATA.glob(files)))
    rel["year"] = rel.period.str[:4].astype(int)
    rel["k"] = rel.period.str[5:].map({"Q1": 1, "H1": 2, "9M": 3, "FY": 4})
    return rel.set_index(["year", "k"]).sort_index()


def single_quarters(rel, cols):
    """Single quarters by subtracting published cumulative figures (Q2 = H1 - Q1, ...)."""
    rows = {}
    for (y, k) in rel.index:
        if k > 1 and (y, k - 1) not in rel.index:
            continue
        cur = rel.loc[(y, k), cols].astype(float)
        if k > 1:
            cur = cur - rel.loc[(y, k - 1), cols].astype(float)
        rows[f"{y}-{QEND[k]}"] = cur
    return pd.DataFrame.from_dict(rows, orient="index")


def hexcel():
    """Hexcel quarterly sales (USD m) from XBRL facts, and the date of each results 8-K."""
    facts = json.loads((DATA / "hexcel_companyfacts.json").read_text())["facts"]["us-gaap"]
    q, ytd = {}, {}
    for tag in ("SalesRevenueGoodsNet", "RevenueFromContractWithCustomerExcludingAssessedTax"):
        for u in facts.get(tag, {}).get("units", {}).get("USD", []):
            if "start" not in u:
                continue
            days = (pd.Timestamp(u["end"]) - pd.Timestamp(u["start"])).days
            if 80 <= days <= 100:
                q[u["end"]] = u["val"] / 1e6
            elif days > 350:
                ytd[u["end"]] = u["val"] / 1e6
    for end, fy in ytd.items():                      # Q4 = full year minus the three quarters
        e = pd.Timestamp(end)
        prev = [(e - pd.offsets.QuarterEnd(i)).strftime("%Y-%m-%d") for i in (1, 2, 3)]
        if end not in q and all(p in q for p in prev):
            q[end] = fy - sum(q[p] for p in prev)
    s = pd.Series(q).sort_index()
    dates = {}
    for r in json.loads((DATA / "hexcel_8k_dates.json").read_text()):
        pe = (pd.Timestamp(r["filing_date"]) - pd.offsets.QuarterEnd(1)).strftime("%Y-%m-%d")
        dates.setdefault(pe, r["filing_date"])
    return s, pd.Series(dates)


def build():
    rel = cumulative("releases_*.csv")
    fam_cols = [f"{f}_cur" for f in FAMS]
    for i, r in rel.iterrows():      # blank family = zero only when the stated ones add up (Stage 1 rule)
        known = r[fam_cols].dropna().sum()
        rel.loc[i, fam_cols] = r[fam_cols].fillna(0) if abs(known - r.deliv_total_cur) < 0.5 else np.nan
    q = single_quarters(rel, ["seg_rev_cur", "seg_rev_prior", "deliv_total_cur"] + fam_cols)
    q.columns = ["rev", "rev_prior", "deliv"] + FAMS
    q["release_date"] = [rel.loc[(int(p[:4]), (int(p[5:7]) // 3)), "release_date"] for p in q.index]
    idx = q.index
    q["Wn"] = q.a220 * WEIGHT["a220"] + q.a320
    q["Ww"] = q.a330 * WEIGHT["a330"] + q.a350 * WEIGHT["a350"] + q.a380 * WEIGHT["a380"]
    q["W"] = q.Wn + q.Ww

    X = pd.DataFrame(index=idx)
    X["gW"] = np.log(q.W / q.W.shift(4))
    X["narrow"] = (q.Wn - q.Wn.shift(4)) / q.W.shift(4)
    X["wide"] = (q.Ww - q.Ww.shift(4)) / q.W.shift(4)
    X["count"] = np.log(q.deliv / q.deliv.shift(4))
    fxd = pd.read_csv(zipfile.ZipFile(DATA / "eurofxref-hist.zip").open("eurofxref-hist.csv"),
                      usecols=["Date", "USD"], parse_dates=["Date"]).set_index("Date")["USD"]
    fxq = pd.to_numeric(fxd, errors="coerce").dropna().sort_index().resample("QE").mean()
    fxq.index = fxq.index.strftime("%Y-%m-%d")
    fx_yoy = np.log(fxq / fxq.shift(4))
    X["fx"] = fx_yoy.reindex(idx)
    X["fx_lag4"] = fx_yoy.shift(4).reindex(idx)
    X["q4"] = (idx.str[5:7] == "12").astype(float)
    y = np.log(q.rev / q.rev_prior)                  # growth on the comparative printed in the same release
    resid = y - X["gW"]
    X["prev_resid"] = resid.shift(1)
    X["resid_lag4"] = resid.shift(4)
    hs, hd = hexcel()
    hg = np.log(hs / hs.shift(4)).reindex(idx)
    hdate = hd.reindex(idx)
    early = pd.to_datetime(hdate) < pd.to_datetime(q.release_date)
    X["hexcel"] = hg.where(early)

    # no-fit forecast from Stage 1: weighted deliveries x revenue per weighted delivery, last 4 quarters
    rpw = (q.rev.rolling(4).sum() / q.W.rolling(4).sum()).shift(1)
    q["nofit"] = q.W * rpw
    q["rpw"] = rpw

    # operating profit (EBIT Adjusted) of the segment
    eb = cumulative("ebit_*.csv")
    eb = eb[~eb.index.duplicated()]
    e = single_quarters(eb, ["seg_ebit_adj_cur", "seg_ebit_adj_prior"]).reindex(idx)
    q["ebit"], q["ebit_prior"] = e.seg_ebit_adj_cur, e.seg_ebit_adj_prior

    info = pd.DataFrame({"airbus_release": q.release_date, "hexcel_release": hdate,
                         "hexcel_sales_usd_m": hs.reindex(idx).round(1), "hexcel_before_airbus": early,
                         "eurusd_quarter_avg": fxq.reindex(idx).round(4)})
    return q, X, y, info


def public_dates(idx, info):
    out = pd.DataFrame(index=idx)
    qe = pd.to_datetime(idx)
    out["public_deliveries_file"] = (qe + pd.Timedelta(days=FILE_LAG_DAYS)).strftime("%Y-%m-%d")  # rule (2026 recorded: 8-9 days)
    out["public_exchange_rate"] = idx                                                             # ECB publishes daily
    out["public_own_last_quarter"] = info["airbus_release"].shift(1)                              # recorded
    out["public_hexcel"] = info["hexcel_release"]                                                 # recorded (8-K date)
    out["airbus_release"] = info["airbus_release"]                                                # recorded
    return out


# ---------------------------------------------------------------- forecasting
def ols_walk(y, X, test_idx, train_mask):
    """Straight-line model on a few inputs, fitted on earlier quarters only. A quarter with a
    missing input falls back on the first input alone (the solo signal)."""
    out = pd.Series(np.nan, index=test_idx)
    for t in test_idx:
        cols = list(X.columns)
        if X.loc[t].isna().any():
            cols = cols[:1]
        tr = train_mask & (y.index < t) & y.notna() & X[cols].notna().all(axis=1)
        A = np.column_stack([np.ones(tr.sum()), X.loc[tr, cols].values])
        beta = np.linalg.lstsq(A, y[tr].values, rcond=None)[0]
        out[t] = beta[0] + X.loc[t, cols].values @ beta[1:]
    return out


def make_models():
    """Fixed tree settings (protocol); only the shrinkage of ridge and lasso is searched,
    inside each training window."""
    return {
        "ridge": lambda: RidgeCV(alphas=np.logspace(-3, 2, 20)),
        "lasso": lambda: LassoCV(cv=KFold(5), alphas=30, max_iter=50000),
        "tree": lambda: DecisionTreeRegressor(max_depth=2, min_samples_leaf=3, random_state=0),
        "forest": lambda: RandomForestRegressor(n_estimators=200, max_depth=3, random_state=0),
        "boost": lambda: GradientBoostingRegressor(n_estimators=50, max_depth=2, learning_rate=0.05, random_state=0),
    }


def ml_walk(y, X, test_idx, train_mask, anchor):
    """All inputs, five models, walk-forward. Inside each training window: gaps are filled from
    the solo signal; the inputs are cut to n/8 (the solo signal, then those most correlated with
    what the solo signal leaves unexplained); inputs are standardised."""
    models = make_models()
    preds = {k: pd.Series(np.nan, index=test_idx) for k in models}
    used = []
    for t in test_idx:
        tr = train_mask & (y.index < t) & y.notna() & X[anchor].notna()
        Xt, yt = X[tr].copy(), y[tr]
        xrow = X.loc[[t]].copy()
        for c in X.columns:
            if Xt[c].isna().any() or xrow[c].isna().any():
                okc = Xt[c].notna()
                b, a = np.polyfit(Xt.loc[okc, anchor], Xt.loc[okc, c], 1)
                Xt.loc[~okc, c] = a + b * Xt.loc[~okc, anchor]
                if xrow[c].isna().any():
                    xrow[c] = a + b * xrow[anchor]
        k = max(1, len(yt) // PER_INPUT)
        b, a = np.polyfit(Xt[anchor], yt, 1)
        left = yt - (a + b * Xt[anchor])
        others = [c for c in X.columns if c != anchor]
        corr = pd.Series({c: abs(np.corrcoef(Xt[c], left)[0, 1]) if Xt[c].std() > 0 else 0.0 for c in others})
        keep = [anchor] + list(corr.sort_values(ascending=False).index[:k - 1])
        mu, sd = Xt[keep].mean(), Xt[keep].std().replace(0, 1)
        A, a_t = ((Xt[keep] - mu) / sd).values, ((xrow[keep] - mu) / sd).values
        row = {"q": t, "n_train": len(yt), "kept": keep}
        for name, mk in models.items():
            mdl = mk().fit(A, yt.values)
            preds[name][t] = mdl.predict(a_t)[0]
            imp = np.abs(mdl.coef_) if hasattr(mdl, "coef_") else mdl.feature_importances_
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
            "avg_miss": round(float(ef.mean()), 0), "avg_miss_simple": round(float(en.mean()), 0)}


def tables(title, S, names, order):
    wide_w = S.pivot(index="forecaster", columns="era", values="wins").reindex(names)
    wide_m = S.pivot(index="forecaster", columns="era", values="avg_miss").reindex(names)
    n = S.groupby("era")["quarters"].max()
    order = [o for o in order if o in wide_w.columns]
    print(f"\n{title}\nQuarters per era:", n.reindex(order).to_dict())
    print("Wins against the harder simple forecast")
    print(wide_w[order].to_string())
    print("Average miss, EUR m")
    print(wide_m[order].to_string())


def edge_check(name, S):
    r = S[S.forecaster == name].set_index("era")
    def one(era):
        return f"{era}: {int(r.wins[era])} of {int(r.quarters[era])}, miss {r.avg_miss[era]:.0f} vs {r.avg_miss_simple[era]:.0f}"
    print(f"  {name}\n    " + "\n    ".join(one(e) for e in r.index))


# ---------------------------------------------------------------- main
def main():
    q, X, y, info = build()
    idx = q.index
    feats = pd.concat([q[["rev", "rev_prior", "deliv"] + FAMS + ["W", "ebit", "ebit_prior"]],
                       y.rename("rev_growth_log"), X.add_prefix("in_"),
                       info.drop(columns="airbus_release"), public_dates(idx, info)], axis=1)
    feats[feats.index >= "2017-09-30"].round(4).to_csv(HERE / "features.csv", index_label="period_end")

    not_covid = pd.Series(~idx.str[:4].isin(COVID), index=idx)
    everything = pd.Series(True, index=idx)
    usable = idx[X["gW"].notna() & y.notna()]
    test_all = list(usable[MIN_TRAIN:])
    test_ml = list(usable[MIN_TRAIN_ML:])
    hold, pre = test_all[-HOLDOUT:], test_all[:-HOLDOUT]
    pre_ml = [t for t in test_ml if t not in hold]
    ux = usable[not_covid[usable]]
    test_ex, test_ex_ml = list(ux[MIN_TRAIN:]), list(ux[MIN_TRAIN_ML:])
    print(f"quarters with the solo signal: {usable[0]}..{usable[-1]} ({len(usable)})")
    print(f"combinations tested {test_all[0]}..{test_all[-1]} ({len(test_all)}): before holdout {len(pre)}, holdout {len(hold)}")
    print(f"machine-learning models tested {test_ml[0]}..{test_ml[-1]} ({len(test_ml)}): before holdout {len(pre_ml)}")
    print(f"outside 2020-23: {len(ux)} quarters with the signal; refitted without those years, tested: "
          f"{len(test_ex)} (combinations), {len(test_ex_ml)} (models)")
    rel, qe = pd.to_datetime(info.airbus_release), pd.to_datetime(pd.Series(idx, index=idx))
    lead_file = (rel - qe).dt.days - FILE_LAG_DAYS
    hx = (rel - pd.to_datetime(info.hexcel_release)).dt.days[usable]
    print("lead of the deliveries file over results, days: Q1-Q3 median",
          lead_file[usable][~usable.str[5:7].isin(["12"])].median(), "| Q4 median", lead_file[usable][usable.str[5:7] == "12"].median())
    print(f"Hexcel released before Airbus in {int(info.hexcel_before_airbus[usable].sum())} of {len(usable)} quarters; "
          f"days earlier: median {hx.median()}, min {hx.min()}, max {hx.max()}")

    # ------------------------------------------------ figure 1: revenue
    rev, prior = q.rev, q.rev_prior
    to_eur = lambda g: prior * np.exp(g)
    naive_year = prior
    naive_growth = prior * (q.rev / q.rev_prior).shift(1)
    judge = pre if not SHOW_HOLDOUT else test_all
    e_year, e_growth = (naive_year - rev).abs()[judge].mean(), (naive_growth - rev).abs()[judge].mean()
    naive = naive_year if e_year <= e_growth else naive_growth
    print(f"\nREVENUE. simple forecasts, average miss: same as a year ago {e_year:.0f}, same growth as last quarter "
          f"{e_growth:.0f} -> harder one: {'a year ago' if e_year <= e_growth else 'same growth'}")

    combos = {
        "solo: weighted deliveries": ["gW"],
        "C1 split (single-aisle, wide-body)": ["narrow", "wide"],
        "C2 exchange rate (deliveries, EUR/USD, EUR/USD a year before)": ["gW", "fx", "fx_lag4"],
        "C3 fourth quarter (deliveries, Q4 flag)": ["gW", "q4"],
        "C4 own disclosure (deliveries, last quarter's and last year's gap)": ["gW", "prev_resid", "resid_lag4"],
        "C5 peer (deliveries, Hexcel sales)": ["gW", "hexcel"],
        "ref: plain delivery count": ["count"],
    }
    F, Fex = {}, {}
    for name, cols in combos.items():
        F[name] = to_eur(ols_walk(y, X[cols], test_all, everything))
        Fex[name] = to_eur(ols_walk(y, X[cols], test_ex, not_covid))
    F["ref: no-fit (deliveries x revenue per delivery, last 4 quarters)"] = q.nofit[test_all]
    Fex["ref: no-fit (deliveries x revenue per delivery, last 4 quarters)"] = q.nofit[test_ex]

    p, used = ml_walk(y, X[ML_INPUTS], test_ml, everything, "gW")
    pex, _ = ml_walk(y, X[ML_INPUTS], test_ex_ml, not_covid, "gW") if test_ex_ml else ({}, None)
    for k in p:
        F[f"ML {k}"] = to_eur(p[k])
        if k in pex:
            Fex[f"ML {k}"] = to_eur(pex[k])

    def miss(name, quarters, store=F, actual=rev):
        return (store[name] - actual).abs()[quarters].mean()
    best_lin = min(["ridge", "lasso"], key=lambda k: miss(f"ML {k}", pre_ml))
    best_tree = min(["tree", "forest", "boost"], key=lambda k: miss(f"ML {k}", pre_ml))
    avg_name = f"ML average of {best_lin} and {best_tree}"
    F[avg_name] = (F[f"ML {best_lin}"] + F[f"ML {best_tree}"]) / 2
    if f"ML {best_lin}" in Fex:
        Fex[avg_name] = (Fex[f"ML {best_lin}"] + Fex[f"ML {best_tree}"]) / 2
    full_lead = [k for k in F if not k.startswith(("ML", "C5"))]
    short_lead = [k for k in F if k.startswith(("ML", "C5"))]
    named_full = min(full_lead, key=lambda k: miss(k, pre))
    named_short = min(short_lead, key=lambda k: miss(k, pre_ml))       # compared on the models' quarters
    print("\nFROZEN CHOICES, revenue (made on", pre[0], "to", pre[-1], "only)")
    print("  target: log of revenue over the year-earlier comparative; forecast = comparative x exp(model)")
    print("  inputs offered to the models:", ML_INPUTS)
    print("  settings: tree depth 2; forest 200 trees depth 3; boosting 50 trees depth 2 rate 0.05;"
          " ridge/lasso shrinkage searched inside each training window")
    print(f"  best linear: {best_lin} | best tree model: {best_tree}")
    print(f"  NAMED, full lead (no peer): {named_full} (miss before holdout {miss(named_full, pre):.0f};"
          f" solo {miss('solo: weighted deliveries', pre):.0f})")
    print(f"  NAMED, may use peer (short lead): {named_short} (miss on the models' {len(pre_ml)} quarters before holdout "
          f"{miss(named_short, pre_ml):.0f}; solo {miss('solo: weighted deliveries', pre_ml):.0f})")

    eras = {"all tested": test_all, "models' quarters": test_ml, "before holdout": pre,
            "models' quarters before holdout": pre_ml,
            "2021-2023": [t for t in test_all if t[:4] in COVID],
            "2024-2026": [t for t in test_all if t[:4] >= "2024"], "holdout (last 8)": hold}
    eras_ex = {"without 2020-23 (refitted)": test_ex}
    if not SHOW_HOLDOUT:
        eras = {k: v for k, v in eras.items() if k in ("before holdout", "models' quarters before holdout", "2021-2023")}
        eras["2024 Q1-Q3"] = [t for t in pre if t[:4] == "2024"]
        eras_ex = {}
    simple = {"simple: same as a year ago": naive_year, "simple: same growth as last quarter": naive_growth}
    rows = []
    for store, er in ((F, eras), (Fex, eras_ex)):
        for name, f in {**simple, **store}.items():
            for era, qs in er.items():
                s = score(f, rev, naive, qs)
                if s:
                    rows.append({"figure": "revenue", "forecaster": name, "era": era, **s})
    S = pd.DataFrame(rows)
    S["named_full_lead"] = S.forecaster.eq(named_full)
    S["named_short_lead"] = S.forecaster.eq(named_short)
    pd.set_option("display.width", 250)
    tables("REVENUE", S, [*simple, *F], [*eras, *eras_ex])

    recs = [r for r in used if SHOW_HOLDOUT or r["q"] in pre_ml]
    imp = pd.DataFrame({"input": ML_INPUTS})
    imp["meaning"] = imp.input.map(PLAIN)
    imp["windows_selected"] = [sum(c in r["kept"] for r in recs) for c in ML_INPUTS]
    imp["of_windows"] = len(recs)
    for k in make_models():
        imp[f"weight_{k}"] = [round(float(np.mean([r[k].get(c, 0.0) for r in recs])), 3) for c in ML_INPUTS]
    imp = imp.sort_values("windows_selected", ascending=False)
    imp.to_csv(HERE / "deep_importance.csv", index=False)
    print("\nInputs the models used (share of each model's weight, averaged over windows)")
    print(imp.drop(columns="meaning").to_string(index=False))
    print("inputs allowed per window: from", recs[0]["n_train"] // PER_INPUT, "to", recs[-1]["n_train"] // PER_INPUT)
    # straight-line weights of the combinations, fitted on everything shown
    lim = y.index <= (test_all[-1] if SHOW_HOLDOUT else pre[-1])
    print("\nCombination weights (fitted on all quarters shown), with t-ratios")
    for name, cols in combos.items():
        ok = lim & y.notna() & X[cols].notna().all(axis=1)
        A = np.column_stack([np.ones(ok.sum()), X.loc[ok, cols].values])
        beta, res = np.linalg.lstsq(A, y[ok].values, rcond=None)[:2]
        se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * res[0] / (ok.sum() - A.shape[1]))
        print(f"  {name}: " + ", ".join(f"{c} {b:+.2f} (t {b / s:+.1f})" for c, b, s in zip(cols, beta[1:], se[1:])))

    # ------------------------------------------------ figure 2: operating profit (Stage 2 only)
    E, Ep = q.ebit, q.ebit_prior
    dE = E - Ep                                         # change on the comparative in the same release
    XE = pd.DataFrame(index=idx)
    XE["d_rev_deliv"] = q.nofit - q.rev_prior           # revenue change implied by deliveries (no fitting)
    XE["d_narrow"] = X["narrow"] * q.rev_prior
    XE["d_wide"] = X["wide"] * q.rev_prior
    XE["fx_eur"] = -X["fx"] * q.rev_prior               # a weaker euro lifts euro profit
    XE["prev_dE"] = dE.shift(1)
    margin_prior = Ep / q.rev_prior
    usable_e = idx[XE["d_rev_deliv"].notna() & dE.notna()]
    test_e = list(usable_e[MIN_TRAIN:])
    hold_e, pre_e = test_e[-HOLDOUT:], test_e[:-HOLDOUT]
    ue = usable_e[not_covid[usable_e]]
    test_e_ex = list(ue[MIN_TRAIN:])
    print(f"\nOPERATING PROFIT. quarters with profit and signal: {len(usable_e)} "
          f"({', '.join(usable_e[:3])} ... {usable_e[-1]}; 2019 Q1 to 2020 Q2 missing)")
    print(f"tested {test_e[0]}..{test_e[-1]} ({len(test_e)}): before holdout {len(pre_e)}, holdout {len(hold_e)};"
          f" refitted without 2020-23, tested: {len(test_e_ex)}")
    nE_year, nE_chg = Ep, Ep + dE.shift(1)
    judge_e = pre_e if not SHOW_HOLDOUT else test_e
    a_, b_ = (nE_year - E).abs()[judge_e].mean(), (nE_chg - E).abs()[judge_e].mean()
    naive_e = nE_year if a_ <= b_ else nE_chg
    print(f"simple forecasts, average miss: same as a year ago {a_:.0f}, same change as last quarter {b_:.0f}"
          f" -> harder one: {'a year ago' if a_ <= b_ else 'same change'}")
    combos_e = {
        "P-solo: deliveries-implied revenue change": ["d_rev_deliv"],
        "P1 split (single-aisle, wide-body)": ["d_narrow", "d_wide"],
        "P2 exchange rate (deliveries, EUR/USD)": ["d_rev_deliv", "fx_eur"],
        "P3 own disclosure (deliveries, last quarter's profit change)": ["d_rev_deliv", "prev_dE"],
    }
    FE, FEex = {}, {}
    for name, cols in combos_e.items():
        FE[name] = Ep + ols_walk(dE, XE[cols], test_e, everything)
        if test_e_ex:
            FEex[name] = Ep + ols_walk(dE, XE[cols], test_e_ex, not_covid)
    FE["P4 no-fit: last year's margin x deliveries-implied revenue"] = (margin_prior * q.nofit)[test_e]
    if test_e_ex:
        FEex["P4 no-fit: last year's margin x deliveries-implied revenue"] = (margin_prior * q.nofit)[test_e_ex]
    named_e = min(FE, key=lambda k: miss(k, pre_e, FE, E))
    print(f"FROZEN CHOICE, operating profit (made on {pre_e[0]} to {pre_e[-1]}, {len(pre_e)} quarters): "
          f"NAMED, full lead: {named_e} (miss {miss(named_e, pre_e, FE, E):.0f})")
    eras_e = {"all tested": test_e, "before holdout": pre_e, "holdout (last 8)": hold_e}
    eras_e_ex = {"without 2020-23 (refitted)": test_e_ex}
    if not SHOW_HOLDOUT:
        eras_e, eras_e_ex = {"before holdout": pre_e}, {}
    simple_e = {"simple: same as a year ago": nE_year, "simple: same change as last quarter": nE_chg}
    rows = []
    for store, er in ((FE, eras_e), (FEex, eras_e_ex)):
        for name, f in {**simple_e, **store}.items():
            for era, qs in er.items():
                s = score(f, E, naive_e, qs)
                if s:
                    rows.append({"figure": "operating profit", "forecaster": name, "era": era, **s})
    SE = pd.DataFrame(rows)
    SE["named_full_lead"] = SE.forecaster.eq(named_e)
    SE["named_short_lead"] = False
    tables("OPERATING PROFIT (EBIT Adjusted)", SE, [*simple_e, *FE], [*eras_e, *eras_e_ex])
    pd.concat([S, SE]).to_csv(HERE / "deep_summary.csv", index=False)

    out = pd.DataFrame({"actual_revenue": rev, **{f"rev | {k}": v for k, v in {**simple, **F}.items()},
                        "actual_profit": E, **{f"profit | {k}": v for k, v in {**simple_e, **FE}.items()}})
    out = out.loc[sorted(set(test_all) | set(test_e))]
    if not SHOW_HOLDOUT:
        out = out.loc[[t for t in out.index if t < hold[0]]]
    out.round(0).to_csv(HERE / "deep_forecasts.csv", index_label="period_end")

    print(f"\nVersions tried: revenue {len(F)} forecasters, operating profit {len(FE)}; each fitted twice "
          f"(with and without 2020-23) = {2 * (len(F) + len(FE))} runs. Stage 1 added 2 (growth model, no-fit).")
    if SHOW_HOLDOUT:
        print("\nNamed forecasters, all cuts:")
        for nm in dict.fromkeys(["solo: weighted deliveries", named_full, named_short]):
            edge_check(nm, S)
        edge_check(named_e, SE)
        print("\nHoldout quarters, revenue: actual vs forecasts")
        cols = ["actual_revenue", "rev | simple: same as a year ago", "rev | solo: weighted deliveries",
                f"rev | {named_full}", f"rev | {named_short}"]
        print(out.loc[hold, list(dict.fromkeys(cols))].round(0).to_string())
        print("\nHoldout quarters, operating profit: actual vs forecasts")
        cols = ["actual_profit", "profit | simple: same as a year ago", "profit | P-solo: deliveries-implied revenue change",
                f"profit | {named_e}"]
        print(out.loc[hold_e, list(dict.fromkeys(cols))].round(0).to_string())


if __name__ == "__main__":
    main()
