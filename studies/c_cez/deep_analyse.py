"""CEZ deep test: Stages 2 (combinations), 3 (machine learning), 4 (tables).

Two figures, each forecast as its change on the same quarter a year earlier:
  A  CEZ Group total electricity generation, TWh a quarter
  B  CEZ Group EBITDA, CZK bn a quarter
Reads reported.csv, cez_quarterly.csv (from deep_build_reported.py) and data/
(Energy-Charts generation, price and carbon files, Pink Sheet, Open-Meteo,
guidance_collected.csv). Writes features.csv, deep_summary.csv,
deep_forecasts.csv and deep_importance.csv.

Run:  .venv/Scripts/python -I studies/c_cez/deep_analyse.py
      add --no-holdout to hide the last eight quarters (used while developing,
      so that no choice was made after seeing them).

Every forecast for a quarter is fitted only on earlier quarters. The walk-forward,
scoring and summary code follows studies/c_pbf_energy/deep_analyse.py.
"""
import glob
import json
import pathlib
import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LassoCV, RidgeCV
from sklearn.model_selection import KFold
from sklearn.tree import DecisionTreeRegressor

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
MIN_COMBO = 12        # quarters of history before a combination's first forecast
MIN_ML = 16           # the same for the machine-learning models
HOLDOUT = 8           # last eight quarters, scored once
PER_INPUT = 8         # at most one input per eight training quarters
FIRST_TEST = "2019-03-31"
COMMON_FROM = "2020-03-31"   # first quarter every forecaster can be tested on
SHOW_HOLDOUT = "--no-holdout" not in sys.argv
COVID = ["2020", "2021", "2022", "2023"]

PLAIN = {
    "nuc": "Czech nuclear output (Energy-Charts)", "lig": "Czech lignite output",
    "hard": "Czech hard-coal output", "gas": "Czech gas-fired output",
    "hydro": "Czech hydro output (river, reservoir, pumped storage)",
    "ren": "Czech solar + wind + biomass output", "load": "Czech electricity demand",
    "hdd": "Prague heating degree days (how cold the quarter was)",
    "dark": "lignite margin: power price minus carbon cost",
    "spark": "gas-plant margin: power price minus gas and carbon cost",
    "prev_rest": "CEZ's own non-nuclear output change, last quarter",
    "vol": "Czech nuclear + lignite output",
    "spotval": "output valued at this quarter's day-ahead price",
    "fwdval": "output valued at the average price of the previous four quarters",
    "co2cost": "lignite output times this quarter's carbon price",
    "co2lag": "lignite output times the previous four quarters' carbon price",
    "ttf": "European gas price", "price": "Czech day-ahead power price",
    "prev_dy": "CEZ's own EBITDA change, last quarter",
    "guid": "EBITDA implied by CEZ's full-year outlook",
}


# ---------------------------------------------------------------- data
def qidx(period_index):
    return period_index.to_timestamp(how="end").normalize().strftime("%Y-%m-%d")


def load_generation():
    """Czech net generation by source, TWh a quarter (Prague time)."""
    parts = []
    for fn in sorted(glob.glob(str(DATA / "ec_public_power_cz_*.json"))):
        d = json.load(open(fn, encoding="utf-8"))
        t = pd.to_datetime(d["unix_seconds"], unit="s", utc=True).tz_convert("Europe/Prague")
        parts.append(pd.DataFrame({p["name"]: p["data"] for p in d["production_types"]}, index=t))
    df = pd.concat(parts)
    df = df[~df.index.duplicated()].sort_index().astype(float)
    step = pd.Series(df.index.to_series().diff().dt.total_seconds().div(3600).values, index=df.index).bfill()
    q = df.index.tz_localize(None).to_period("Q")
    e = (df.mul(step, axis=0) / 1e6).groupby(q).sum(min_count=1)
    out = pd.DataFrame({
        "nuc": e["Nuclear"], "lig": e["Fossil brown coal / lignite"], "hard": e["Fossil hard coal"],
        "gas": e["Fossil gas"],
        "hydro": e["Hydro Run-of-River"] + e["Hydro water reservoir"] + e["Hydro pumped storage"],
        "ren": e["Solar"] + e["Wind onshore"] + e["Biomass"], "load": e["Load"]})
    last = df["Nuclear"].dropna().index.max()
    out.index = qidx(out.index)
    return out, last


def load_prices():
    """Czech day-ahead price (EUR/MWh) and EU carbon auction price (EUR/t), quarterly means."""
    parts = []
    for fn in sorted(glob.glob(str(DATA / "ec_price_cz_*.json"))):
        d = json.load(open(fn, encoding="utf-8"))
        t = pd.to_datetime(d[0]["xAxisValues"], unit="ms", utc=True).tz_convert("Europe/Prague")
        price, co2 = None, None
        for s in d:
            n = s["name"]
            n = n[0]["en"] if isinstance(n, list) else n.get("en") if isinstance(n, dict) else n
            v = pd.Series(s["data"], dtype=float)
            if n.startswith("Day Ahead Auction"):
                price = v if price is None else price.fillna(v)
            elif n.startswith("CO2") and "EU" in n:
                co2 = v
        parts.append(pd.DataFrame({"price": price.values, "co2": co2.values}, index=t[:len(price)]))
    df = pd.concat(parts)
    df = df[~df.index.duplicated()].sort_index()
    q = df.groupby(df.index.tz_localize(None).to_period("Q")).mean()
    q.index = qidx(q.index)
    return q


def load_pink():
    """World Bank Pink Sheet: European gas ($/mmbtu), quarterly mean."""
    d = pd.read_excel(DATA / "CMO-Historical-Data-Monthly.xlsx", sheet_name="Monthly Prices", header=None, skiprows=4)
    names = d.iloc[0]
    col = [i for i, n in enumerate(names) if str(n).startswith("Natural gas, Europe")][0]
    body = d.iloc[2:]
    m = pd.PeriodIndex(body[0].astype(str).str.replace("M", "-"), freq="M")
    s = pd.Series(pd.to_numeric(body[col], errors="coerce").values, index=m)
    q = s.groupby(s.index.asfreq("Q")).mean()
    q.index = qidx(q.index)
    return q


def load_weather():
    d = json.load(open(DATA / "openmeteo_prague.json", encoding="utf-8"))["daily"]
    t = pd.Series(d["temperature_2m_mean"], index=pd.to_datetime(d["time"]), dtype=float)
    hdd = (18.0 - t).clip(lower=0)
    q = hdd.groupby(hdd.index.to_period("Q")).sum()
    q.index = qidx(q.index)
    return q


def guidance_implied(eb):
    """The quarter's EBITDA implied by CEZ's latest full-year outlook: outlook
    midpoint minus what was already reported this year, shared over the remaining
    quarters in last year's proportions. Uses only releases before the quarter's own."""
    g = pd.read_csv(DATA / "guidance_collected.csv")
    g["mid"] = (g["ebitda_low_czk_bn"] + g["ebitda_high_czk_bn"]) / 2
    out, when = {}, {}
    for _, r in g.iterrows():
        y = int(r["guidance_year"])
        k = 0 if r["which_results"].startswith("FY") else {"Q1": 1, "H1": 2, "9M": 3}[r["which_results"][:2]]
        qs = [f"{y}-03-31", f"{y}-06-30", f"{y}-09-30", f"{y}-12-31"]
        ly = [f"{y - 1}-03-31", f"{y - 1}-06-30", f"{y - 1}-09-30", f"{y - 1}-12-31"]
        if not all(x in eb.index for x in ly) or eb[ly].isna().any():
            continue
        ytd = eb[qs[:k]].sum() if k else 0.0
        out[qs[k]] = (r["mid"] - ytd) * eb[ly[k]] / eb[ly[k:]].sum()
        when[qs[k]] = r["release_date"]
    return pd.Series(out), pd.Series(when)


def build():
    rep = pd.read_csv(HERE / "reported.csv").set_index("period_end")
    cq = pd.read_csv(HERE / "cez_quarterly.csv").set_index("period_end")
    col = pd.read_csv(DATA / "reported_collected.csv")
    idx = rep.index
    total = rep["reported_value"].astype(float)
    nuc = pd.read_csv(HERE / "reported_nuclear.csv").set_index("period_end")["reported_value"].astype(float)
    # CEZ coal output by single quarter, from the Stage 1 running totals
    col[["kind", "year"]] = col["period_label"].str.split(expand=True)
    piv = col.pivot(index="year", columns="kind", values="coal_twh").astype(float)
    coal = {}
    for y, r in piv.iterrows():
        coal[f"{y}-03-31"], coal[f"{y}-06-30"] = r["Q1"], r["H1"] - r["Q1"]
        coal[f"{y}-09-30"], coal[f"{y}-12-31"] = r["9M"] - r["H1"], r["FY"] - r["9M"]
    coal = pd.Series(coal).reindex(idx)
    ebitda = cq["ebitda"].reindex(idx)

    ec, last_point = load_generation()
    ec = ec.reindex(idx)
    px = load_prices().reindex(idx)
    L = ec.copy()
    L["hdd"] = load_weather().reindex(idx)
    L["price"], L["co2"] = px["price"], px["co2"]
    L["ttf"] = load_pink().reindex(idx)
    gas_mwh = L["ttf"] * 3.412                      # $/mmbtu -> $/MWh (dollar taken as euro)
    L["dark"] = L["price"] - L["co2"]               # lignite emits about 1 t CO2 per MWh
    L["spark"] = L["price"] - 2 * gas_mwh - 0.4 * L["co2"]
    L["vol"] = L["nuc"] + L["lig"]
    L["spotval"] = L["vol"] * L["price"] / 1000     # EUR bn
    plag = L["price"].shift(1).rolling(4).mean()
    clag = L["co2"].shift(1).rolling(4).mean()
    L["fwdval"] = L["vol"] * plag / 1000
    L["co2cost"] = L["lig"] * L["co2"] / 1000
    L["co2lag"] = L["lig"] * clag / 1000
    D = L.diff(4)
    D["prev_rest"] = (total - nuc).diff(4).shift(1)
    D["prev_dy"] = ebitda.diff(4).shift(1)
    gi, gwhen = guidance_implied(ebitda)
    L["guid"] = gi.reindex(idx)
    D["guid"] = L["guid"] - ebitda.shift(4)

    # no-fit, share-scaled forecasts of total generation (family 1)
    ec_coal = ec["lig"] + ec["hard"]
    other = total - nuc - coal
    c1a = nuc.shift(4) * ec["nuc"] / ec["nuc"].shift(4) + coal.shift(4) * ec_coal / ec_coal.shift(4) + other.shift(4)
    ec_oth = ec["gas"] + ec["hydro"]
    c1b = ((nuc / ec["nuc"]).shift(1) * ec["nuc"] + (coal / ec_coal).shift(1) * ec_coal
           + (other / ec_oth).shift(1) * ec_oth)
    info = pd.DataFrame({"release_date": rep["release_date"], "guidance_date": gwhen.reindex(idx)})
    cez = pd.DataFrame({"total": total, "nuclear": nuc, "coal": coal, "other": other, "ebitda": ebitda})
    return cez, cq, L, D, info, {"c1a": c1a, "c1b": c1b}, last_point


def public_dates(idx, info):
    """Date each group of inputs became public (rules unless marked recorded)."""
    qe = pd.to_datetime(idx)
    out = pd.DataFrame(index=idx)
    out["public_generation_price_carbon"] = (qe + pd.Timedelta(days=1)).strftime("%Y-%m-%d")   # Energy-Charts, next day
    out["public_gas_price"] = (qe + pd.Timedelta(days=5)).strftime("%Y-%m-%d")     # Pink Sheet, early next month
    out["public_weather"] = (qe + pd.Timedelta(days=7)).strftime("%Y-%m-%d")       # Open-Meteo archive delay
    out["public_own_last_quarter"] = info["release_date"].shift(1)                 # recorded
    out["public_guidance"] = info["guidance_date"]                                 # recorded
    out["cez_release"] = info["release_date"]                                      # recorded
    return out


# ---------------------------------------------------------------- forecasting
def ols_walk(y, X, base, test_idx, train_mask, min_train=MIN_COMBO, window=None):
    """Straight-line model on a few inputs, fitted on earlier quarters only."""
    out = pd.Series(np.nan, index=test_idx)
    ok = train_mask & y.notna() & X.notna().all(axis=1)
    for t in test_idx:
        tr = ok & (y.index < t)
        if tr.sum() < min_train or X.loc[t].isna().any() or np.isnan(base[t]):
            continue
        rows = y.index[tr][-window:] if window else y.index[tr]
        A = np.column_stack([np.ones(len(rows)), X.loc[rows].values])
        beta = np.linalg.lstsq(A, y[rows].values, rcond=None)[0]
        out[t] = base[t] + beta[0] + X.loc[t].values @ beta[1:]
    return out


def make_models():
    """Tree settings are fixed (protocol); only the shrinkage strength is searched."""
    return {
        "ridge": lambda: RidgeCV(alphas=np.logspace(-2, 3, 20)),
        "lasso": lambda: LassoCV(cv=KFold(5), alphas=30, max_iter=20000),
        "tree": lambda: DecisionTreeRegressor(max_depth=2, random_state=0),
        "forest": lambda: RandomForestRegressor(n_estimators=200, max_depth=3, random_state=0),
        "boost": lambda: GradientBoostingRegressor(n_estimators=50, max_depth=2, learning_rate=0.05, random_state=0),
    }


def ml_walk(y, X, base, test_idx, train_mask, anchor):
    """All inputs, five models, walk-forward. Inside each training window: gaps
    are filled from the anchor input, the inputs are cut to the n/8 most
    correlated with the target, and inputs are standardised."""
    models = make_models()
    preds = {k: pd.Series(np.nan, index=test_idx) for k in models}
    used = []
    for t in test_idx:
        tr = train_mask & (y.index < t) & y.notna() & X[anchor].notna()
        if tr.sum() < MIN_ML or np.isnan(X.loc[t, anchor]) or np.isnan(base[t]):
            continue
        Xt, yt = X[tr].copy(), y[tr]
        xrow = X.loc[[t]].copy()
        for c in X.columns:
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
            imp = np.abs(mdl.coef_) if hasattr(mdl, "coef_") else mdl.feature_importances_
            imp = imp / imp.sum() if imp.sum() > 0 else imp
            row[name] = dict(zip(keep, imp))
        used.append(row)
    return preds, used


def score(f, actual, naive, quarters):
    q = [x for x in quarters if x in f.index and not np.isnan(f[x]) and not np.isnan(naive[x])]
    if not q:
        return None
    ef, en = (f[q] - actual[q]).abs(), (naive[q] - actual[q]).abs()
    return {"quarters": len(q), "wins": int((ef < en).sum()), "win_share": round(float((ef < en).mean()), 2),
            "avg_miss": round(float(ef.mean()), 3), "avg_miss_simple": round(float(en.mean()), 3)}


# ---------------------------------------------------------------- one figure
def run_figure(tag, unit, level, D, combos, nofit, ml_cols, anchor, uses_company, benchmark=None):
    idx = level.index
    y, base = level.diff(4), level.shift(4)
    everything = pd.Series(True, index=idx)
    not_covid = pd.Series(~idx.str[:4].isin(COVID), index=idx)
    test_all = [t for t in idx if t >= FIRST_TEST and not np.isnan(level[t])]
    common = [t for t in test_all if t >= COMMON_FROM]
    hold, pre = common[-HOLDOUT:], common[:-HOLDOUT]
    test_ex = [t for t in test_all if not_covid[t]]
    print("\n" + "=" * 100)
    print(f"FIGURE {tag} ({unit}). Reported quarters {level.dropna().index[0]}..{level.dropna().index[-1]} "
          f"({level.notna().sum()}); year-on-year change available from {y.dropna().index[0]}")
    print(f"common tested quarters {common[0]}..{common[-1]} ({len(common)}); before holdout {len(pre)}; "
          f"holdout {hold[0]}..{hold[-1]} ({len(hold)}); combinations also tested on 2019")

    simple = {"simple: same as last quarter": level.shift(1), "simple: same as a year ago": level.shift(4),
              "simple: same year-on-year growth as last quarter": level.shift(4) * level.shift(1) / level.shift(5)}
    sm = {k: float((v - level).abs()[pre].mean()) for k, v in simple.items()}
    hard_name = min(sm, key=sm.get)
    naive = simple[hard_name]
    print("simple forecasts, average miss before the holdout:", {k[8:]: round(v, 3) for k, v in sm.items()},
          "\n  -> harder one:", hard_name[8:])

    F, Fex = {}, {}
    for name, f in nofit.items():
        F[name], Fex[name] = f.reindex(test_all), f.reindex(test_ex)
    for name, (cols, window) in combos.items():
        F[name] = ols_walk(y, D[cols], base, test_all, everything, window=window)
        Fex[name] = ols_walk(y, D[cols], base, test_ex, not_covid, window=window)
    p, used = ml_walk(y, D[ml_cols], base, test_all, everything, anchor)
    pex, _ = ml_walk(y, D[ml_cols], base, test_ex, not_covid, anchor)
    for k in p:
        F[f"ML {k}"], Fex[f"ML {k}"] = p[k], pex[k]

    def miss(name, quarters):
        return float((F[name] - level).abs()[quarters].mean())

    # ---- choices frozen on the quarters before the holdout
    best_lin = min(["ridge", "lasso"], key=lambda k: miss(f"ML {k}", pre))
    best_tree = min(["tree", "forest", "boost"], key=lambda k: miss(f"ML {k}", pre))
    avg_name = f"ML average of {best_lin} and {best_tree}"
    for store in (F, Fex):
        store[avg_name] = (store[f"ML {best_lin}"] + store[f"ML {best_tree}"]) / 2
    free = [k for k in F if not k.startswith("ML") and k not in uses_company]
    named_free = min(free, key=lambda k: miss(k, pre))
    named_any = min(F, key=lambda k: miss(k, pre))
    print(f"\nFROZEN CHOICES for figure {tag} (made on {pre[0]} to {pre[-1]} only, {len(pre)} quarters)")
    print("  target: change on the same quarter a year earlier; forecast = year-ago value + predicted change")
    print("  machine-learning inputs:", ml_cols)
    print(f"  settings: ridge/lasso shrinkage chosen inside each training window; tree depth 2; forest 200 trees depth 3; "
          f"boosting 50 trees depth 2 rate 0.05; inputs cut to n/{PER_INPUT} by correlation inside each window")
    print(f"  training length: at least {MIN_COMBO} quarters (combinations), {MIN_ML} (models)")
    print("  best linear model:", best_lin, "| best tree model:", best_tree)
    print(f"  NAMED FORECASTER, free market data only: {named_free} (miss {miss(named_free, pre):.3f})")
    print(f"  NAMED FORECASTER, may use CEZ's own disclosures: {named_any} (miss {miss(named_any, pre):.3f})")
    print(f"  simple forecast to beat: {hard_name[8:]} (miss {sm[hard_name]:.3f})")

    eras = {"all from 2020": common, "before holdout": pre, "2019 (combinations only)": [t for t in test_all if t < COMMON_FROM],
            "2020-2023": [t for t in common if t[:4] in COVID], "2024-2026": [t for t in common if t[:4] >= "2024"],
            "holdout (last 8)": hold}
    eras_ex = {"without 2020-23 (refitted)": test_ex,
               "without 2020-23, before holdout": [t for t in test_ex if t not in hold],
               "without 2020-23, holdout": hold}
    if not SHOW_HOLDOUT:
        eras = {k: v for k, v in eras.items() if k in ("before holdout", "2019 (combinations only)", "2020-2023")}
        eras["2024 Q1-Q3"] = [t for t in pre if t[:4] == "2024"]
        eras_ex = {"without 2020-23, before holdout": eras_ex["without 2020-23, before holdout"]}
    allf = {**simple, **({"company: guidance-implied quarter": benchmark} if benchmark is not None else {}), **F}
    allfex = {**simple, **({"company: guidance-implied quarter": benchmark} if benchmark is not None else {}), **Fex}
    rows = []
    for store, er in ((allf, eras), (allfex, eras_ex)):
        for name, f in store.items():
            for era, qs in er.items():
                s = score(f, level, naive, qs)
                if s:
                    rows.append({"figure": tag, "forecaster": name, "era": era, **s})
    S = pd.DataFrame(rows)
    S["named_free_data"] = S["forecaster"].eq(named_free)
    S["named_with_company"] = S["forecaster"].eq(named_any)
    order = [*eras, *eras_ex]
    ww = S.pivot(index="forecaster", columns="era", values="wins").reindex(list(allf))[order]
    wm = S.pivot(index="forecaster", columns="era", values="avg_miss").reindex(list(allf))[order]
    wn = S.pivot(index="forecaster", columns="era", values="quarters").reindex(list(allf))[order]
    short = {o: o.replace("without 2020-23", "ex").replace(" (combinations only)", "").replace(" (refitted)", "")
             .replace("before holdout", "pre-hold").replace(" (last 8)", "") for o in order}
    print("\nQuarters scored (max per era):", wn.max().astype(int).to_dict())
    print("ML models have fewer quarters where training is short:",
          wn.loc["ML ridge"].dropna().astype(int).to_dict())
    print("\nWins against the harder simple forecast")
    print(ww.rename(columns=short).to_string(na_rep="-", float_format=lambda v: f"{v:.0f}"))
    print(f"\nAverage miss, {unit}")
    print(wm.rename(columns=short).to_string(na_rep="-"))

    recs = [r for r in used if r["q"] in common and (SHOW_HOLDOUT or r["q"] in pre)]
    imp = pd.DataFrame({"figure": tag, "input": ml_cols})
    imp["meaning"] = imp["input"].map(PLAIN)
    imp["windows_selected"] = [sum(c in r["kept"] for r in recs) for c in ml_cols]
    imp["of_windows"] = len(recs)
    for k in make_models():
        imp[f"weight_{k}"] = [round(float(np.mean([r[k].get(c, 0.0) for r in recs])), 3) for c in ml_cols]
    imp = imp.sort_values("windows_selected", ascending=False)
    print("\nInputs the models used (share of each model's weight, averaged over windows)")
    print(imp.drop(columns=["meaning", "figure"]).to_string(index=False))
    print("inputs allowed per window: from", recs[0]["n_train"] // PER_INPUT, "to", recs[-1]["n_train"] // PER_INPUT)
    print(f"Versions tried for figure {tag}: {len(F)} forecasters, each fitted twice (with and without 2020-23) "
          f"= {2 * len(F)} runs")

    out = pd.DataFrame({"actual": level, **allf}).loc[test_all]
    if SHOW_HOLDOUT:
        cols = list(dict.fromkeys(["actual", hard_name, *([] if benchmark is None else ["company: guidance-implied quarter"]),
                                   [k for k in F if k.startswith("solo")][0], named_free, named_any]))
        print("\nHoldout quarters, actual vs forecasts")
        print(out.loc[hold, cols].round(2).to_string())
    else:
        out = out.loc[[t for t in test_all if t not in hold]]
    out.insert(0, "figure", tag)
    return S, imp, out, len(F)


def main():
    cez, cq, L, D, info, c1, last_point = build()
    idx = cez.index
    feats = pd.concat([cez.add_prefix("cez_"), L.add_prefix("lvl_"), D.add_prefix("chg_"),
                       pd.DataFrame(c1).add_prefix("nofit_"), public_dates(idx, info)], axis=1)
    feats.round(4).to_csv(HERE / "features.csv")
    pd.set_option("display.width", 250)
    print("Energy-Charts generation data to", last_point)
    days = (pd.to_datetime(info["release_date"]) - pd.to_datetime(idx)).dt.days
    q4 = idx.str[5:7] == "12"
    print(f"CEZ release, days after quarter end: Q1-Q3 {days[~q4].min()} to {days[~q4].max()} (median {days[~q4].median():.0f}); "
          f"Q4 {days[q4].min()} to {days[q4].max()} (median {days[q4].median():.0f})")
    gd = (pd.to_datetime(info["release_date"]) - pd.to_datetime(info["guidance_date"])).dt.days
    print(f"Outlook used for a quarter is published {gd.min():.0f} to {gd.max():.0f} days before that quarter's results")

    # how steady is CEZ's share of Czech output, by source (CEZ gross incl. abroad / Czech net)
    ec = L.reindex(cq.index)
    sh = pd.DataFrame({"nuclear": cq["nuclear"] / ec["nuc"], "coal": cq["coal"] / (ec["lig"] + ec["hard"]),
                       "gas": cq["gas"] / ec["gas"], "hydro": cq["hydro"] / ec["hydro"]}).dropna()
    yr = sh.groupby(sh.index.str[:4]).mean().round(2)
    print("\nCEZ output / Czech output from Energy-Charts, average by year (2017 on):")
    print(yr.T.to_string())
    print("typical quarter-to-quarter move in that ratio (median absolute % change):",
          (sh.pct_change().abs().median() * 100).round(1).to_dict())
    mix = cq.loc[cq.index >= "2025-12-31", ["nuclear", "coal", "gas", "hydro", "solar", "wind", "biomass"]].sum()
    print("CEZ output mix, last four quarters, % of total:", (mix / mix.sum() * 100).round(1).to_dict())

    combos_a = {
        "solo: nuclear + lignite": (["nuc", "lig"], None),
        "A2 all sources (nuclear, lignite, gas, hydro)": (["nuc", "lig", "gas", "hydro"], None),
        "A3 margins (nuclear, lignite, lignite margin, gas margin)": (["nuc", "lig", "dark", "spark"], None),
        "A4 weather and demand (nuclear, lignite, degree days, load)": (["nuc", "lig", "hdd", "load"], None),
        "A5 own disclosure (nuclear, lignite, last non-nuclear change)": (["nuc", "lig", "prev_rest"], None),
        "A6 timing (solo, last 12 quarters only)": (["nuc", "lig"], 12),
    }
    nofit_a = {"A1a share-scaled, year-ago shares (no fit)": c1["c1a"],
               "A1b share-scaled, last-quarter shares (no fit)": c1["c1b"]}
    ml_a = ["nuc", "lig", "hard", "gas", "hydro", "ren", "load", "hdd", "dark", "spark", "prev_rest"]
    Sa, Ia, Oa, na = run_figure("A total generation", "TWh", cez["total"], D, combos_a, nofit_a, ml_a, "nuc",
                                uses_company=["A5 own disclosure (nuclear, lignite, last non-nuclear change)"])

    combos_b = {
        "solo: output volume (nuclear + lignite)": (["vol"], None),
        "B1 spot value (output x spot price, carbon cost)": (["spotval", "co2cost"], None),
        "B2 forward proxy (output x last year's price, last year's carbon)": (["fwdval", "co2lag"], None),
        "B3 spot + forward (spot value, forward value, carbon cost)": (["spotval", "fwdval", "co2cost"], None),
        "B4 gas (spot value, gas price)": (["spotval", "ttf"], None),
        "B5 guidance, refitted": (["guid"], None),
        "B6 guidance + spot value": (["guid", "spotval"], None),
        "B7 guidance + own last change": (["guid", "prev_dy"], None),
    }
    ml_b = ["vol", "spotval", "fwdval", "co2cost", "co2lag", "ttf", "price", "hdd", "prev_dy", "guid"]
    Sb, Ib, Ob, nb = run_figure("B group EBITDA", "CZK bn", cez["ebitda"], D, combos_b, {}, ml_b, "spotval",
                                uses_company=["B5 guidance, refitted", "B6 guidance + spot value",
                                              "B7 guidance + own last change"], benchmark=L["guid"])

    pd.concat([Sa, Sb]).to_csv(HERE / "deep_summary.csv", index=False)
    pd.concat([Ia, Ib]).to_csv(HERE / "deep_importance.csv", index=False)
    pd.concat([Oa, Ob]).round(3).to_csv(HERE / "deep_forecasts.csv")
    print(f"\nVersions tried in this deep test: {na} + {nb} = {na + nb} forecasters, each fitted twice "
          f"= {2 * (na + nb)} runs. Stage 1 added 3 (nuclear; total with expanding and rolling fit).")


if __name__ == "__main__":
    main()
