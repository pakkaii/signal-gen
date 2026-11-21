"""Pooled US refiners deep test (version 2 protocol): does anything, including
alternative data, forecast each refiner's reported margin per barrel better than
the crack spread?

Run:  .venv/Scripts/python -I studies/f_refiners/analyse.py [--no-holdout]

Reads panel.csv (build_panel.py), refineries.csv / refinery_years.csv / refinery_ports.csv
and data/ (get_data.py). Writes features.csv, summary.csv, forecasts.csv, alt_checks.csv,
importance.csv and timeline.csv.

Target: the change in margin per barrel from the previous quarter (the forecast is last
quarter's margin plus the modelled change). Every model is fitted only on earlier quarters,
by date, so no company's future reaches another company's past.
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

FIRST_TEST = "2019-03-31"       # 2015 to 2018 (16 quarters) are training only, as in the PBF pilot
MIN_QUARTERS = 30               # a company needs this many quarterly changes to be in the panel
ALT = ["util", "heat", "port"]
# quarters where the reported line changed meaning: the change into that quarter is not used
BREAKS = {("CVI", "2018-06-30"): "switch from FIFO-adjusted margin per crude barrel to unadjusted margin per total throughput barrel",
          ("DK", "2017-09-30"): "Alon refineries (Big Spring, Krotz Springs) join the average"}
pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 30)


# ---------------------------------------------------------------- data
def load_panel():
    p = pd.read_csv(HERE / "panel.csv")
    p = p[p["period_end"] >= "2014-09-30"].sort_values(["company", "period_end"]).reset_index(drop=True)
    key = p.set_index(["company", "period_end"])["margin"]
    pe = pd.to_datetime(p["period_end"])
    prev_q = (pe - pd.offsets.QuarterEnd(1)).dt.strftime("%Y-%m-%d")
    year_q = (pe - pd.offsets.QuarterEnd(4)).dt.strftime("%Y-%m-%d")
    p["prev"] = [key.get((c, q), np.nan) for c, q in zip(p["company"], prev_q)]
    p["year_ago_margin"] = [key.get((c, q), np.nan) for c, q in zip(p["company"], year_q)]
    tk = p.set_index(["company", "period_end"])["throughput_kbd"]
    p["prev_tput"] = [tk.get((c, q), np.nan) for c, q in zip(p["company"], prev_q)]
    p["dm"] = p["margin"] - p["prev"]
    for (c, q) in BREAKS:
        p.loc[(p["company"] == c) & (p["period_end"] == q), ["dm", "prev"]] = np.nan
    p = p[p["period_end"] >= "2014-12-31"].reset_index(drop=True)
    n = p.groupby("company")["dm"].apply(lambda s: s.notna().sum())
    keep = sorted(n[n >= MIN_QUARTERS].index)
    print("quarterly changes per company:", n.to_dict(), "-> in the panel:", keep)
    return p[p["company"].isin(keep)].reset_index(drop=True), keep


def peer_change(p, days_before=None):
    """Average margin change of the panel companies whose release for the same quarter was
    public before this row's cut-off (its own release date, or that minus days_before)."""
    out, n = pd.Series(np.nan, index=p.index), pd.Series(0, index=p.index)
    rd = pd.to_datetime(p["release_date"])
    for q, g in p.groupby("period_end"):
        for i in g.index:
            cut = rd[i] - pd.Timedelta(days=days_before or 0)
            o = g[(rd[g.index] < cut) & g["dm"].notna() & (g.index != i)]
            if len(o):
                out[i], n[i] = o["dm"].mean(), len(o)
    return out, n


def design(p, D, companies):
    """Input tables. Linear models get a separate crack-spread slope per company (the
    company enters through its own slope); tree models get the crack and a 0/1 column per company."""
    per = p["period_end"]
    dum = pd.DataFrame({f"is_{c}": (p["company"] == c).astype(float) for c in companies})
    slope = pd.DataFrame({f"crack_{c}": D["crack"] * dum[f"is_{c}"] for c in companies})
    heat = D["heat"].where(D["heat"].notna() | (per <= F_LAST_HEAT), 0.0)       # after the archive ends: "no news"
    port = D["port"].where(D["port"].notna() | (per < "2019-06-30"), 0.0)        # inland companies: "no news"
    extra = {"conv": D[["cracklag", "bw"]],
             "conv+util+heat": pd.concat([D[["cracklag", "bw", "util"]], heat.rename("heat")], axis=1),
             "conv+util+heat+port": pd.concat([D[["cracklag", "bw", "util"]], heat.rename("heat"), port.rename("port")], axis=1)}
    lin = {k: pd.concat([slope, v], axis=1) for k, v in extra.items()}
    tree = {k: pd.concat([D[["crack"]], v, dum], axis=1) for k, v in extra.items()}
    return lin, tree, slope, dum


# ---------------------------------------------------------------- main
def main():
    global F_LAST_HEAT
    p, companies = load_panel()
    daily, _ = F.load()
    F_LAST_HEAT = daily["heat"][2020].index.max().strftime("%Y-%m-%d")
    L, D = F.build(p, daily)
    D["peer"], p["n_peers_before"] = peer_change(p)
    per, co = p["period_end"], p["company"]
    y, base, actual = p["dm"], p["prev"], p["margin"]

    feats = pd.concat([p[["company", "period_end", "margin", "prev", "dm", "throughput_kbd", "release_date", "n_peers_before"]],
                       L.add_prefix("lvl_"), D.add_prefix("chg_"), F.public_dates(p)], axis=1)
    feats.round(4).to_csv(HERE / "features.csv", index=False)

    periods_all = sorted(per[y.notna() & D["crack"].notna()].unique())
    test_all = [t for t in periods_all if t >= FIRST_TEST]
    pre, hold = dh.split_holdout(test_all)
    test_ex = [t for t in test_all if t[:4] not in dh.COVID]
    notcov = dh.not_covid(per)
    print(f"quarters {periods_all[0]}..{periods_all[-1]}; tested {test_all[0]}..{test_all[-1]} ({len(test_all)}); "
          f"holdout {hold[0]}..{hold[-1]}; heat archive ends {F_LAST_HEAT}")
    lead = (pd.to_datetime(p["release_date"]) - pd.to_datetime(per)).dt.days
    print("release, days after quarter end (median by company):", lead.groupby(co).median().to_dict())
    print("companies already reported when each company reports (mean):", p["n_peers_before"].groupby(co).mean().round(1).to_dict())

    # ---- simple forecasts; the harder one is fixed here, on the quarters before the holdout
    in_pre = per.isin(pre) & y.notna()
    nname, naive, nmiss = dh.harder_naive(actual, {"same as last quarter": p["prev"], "same as a year ago": p["year_ago_margin"]},
                                          in_pre & p["year_ago_margin"].notna())
    print("simple forecasts, average miss before the holdout:", {k: round(v, 2) for k, v in nmiss.items()}, "-> harder:", nname)
    naive = p["prev"]

    # ---- "does the alternative data see the plant?" (not a forecast; no versions counted)
    dl_tput = np.log(p["throughput_kbd"] / p["prev_tput"])
    solo_resid = pd.Series(np.nan, index=p.index)
    for c in companies:
        m = (co == c) & y.notna() & D["crack"].notna() & ~per.isin(hold)
        b = np.polyfit(D.loc[m, "crack"], y[m], 1)
        solo_resid[m] = y[m] - np.polyval(b, D.loc[m, "crack"])
    chk = []
    for a in ALT + ["calls"]:
        for c in companies + ["ALL"]:
            m = (D[a].notna() & ~per.isin(hold)) & ((co == c) if c != "ALL" else True)
            if m.sum() < 8:
                continue
            chk.append({"input": a, "company": c, "quarters": int(m.sum()),
                        "corr_with_throughput_change": round(D.loc[m, a].corr(dl_tput[m]), 2),
                        "corr_with_margin_change": round(D.loc[m, a].corr(y[m]), 2),
                        "corr_with_what_the_crack_misses": round(D.loc[m, a].corr(solo_resid[m]), 2)})
    chk = pd.DataFrame(chk)
    chk.to_csv(HERE / "alt_checks.csv", index=False)
    print("\nAlternative inputs against throughput and margin (quarters before the holdout)")
    print(chk.to_string(index=False))

    lin, tree = dh.linear_models(), dh.tree_models()
    FC, FX = {}, {}                 # forecasts fitted on everything earlier / refitted without 2020-23
    kind = {}                       # forecaster -> family label

    def run(name, X, mk, family, min_train=12, ex=True, rows=None):
        Xr = X if rows is None else X.where(rows, np.nan) if isinstance(X, pd.Series) else X[rows].reindex(X.index)
        FC[name] = dh.walk_forward(y, Xr, base, per, test_all, mk, min_train_periods=min_train)
        if ex:
            FX[name] = dh.walk_forward(y, Xr, base, per, test_ex, mk, train_mask=notcov, min_train_periods=min_train)
        kind[name] = family

    # ---- 1. per company: solo crack, no-fit, conventional, and crack plus each alternative input
    for c in companies:
        rows = co == c
        run(f"{c} solo crack", D[["crack"]], dh.ols, "solo", rows=rows)
        run(f"{c} no-fit crack", D[["crack"]], dh.no_fit, "nofit", rows=rows)
        for mname, mk in lin.items():
            run(f"{c} conventional {mname}", D[["crack", "cracklag", "bw"]], mk, f"conv {mname}", rows=rows)
            for a in ALT:
                if D.loc[rows, a].notna().sum() >= 16:
                    run(f"{c} crack+{a} {mname}", D[["crack", a]], mk, f"crack+{a} {mname}", rows=rows, ex=(a != "port"))
    # stitch the per-company forecasters into one series per family
    fams = list(dict.fromkeys(kind.values()))
    for store in (FC, FX):
        for fam in fams:
            parts = [store[n] for n in list(store) if kind.get(n) == fam]
            if parts:
                store[f"by company: {fam}"] = pd.concat(parts, axis=1).bfill(axis=1).iloc[:, 0]
    per_company_names = [n for n in kind]
    n_per_company = len(per_company_names)

    # ---- 2. pooled panel
    X_lin, X_tree, slope, dum = design(p, D, companies)
    pooled = []
    run("pooled solo crack (one slope)", D[["crack"]], dh.ols, "pooled", min_train=16)
    pooled.append("pooled solo crack (one slope)")
    imps = {}
    for setname in X_lin:
        mt = 12 if "port" in setname else 16
        for mname, mk in lin.items():
            n = f"pooled {mname}: {setname}"
            imps[n] = []
            FC[n] = dh.walk_forward(y, X_lin[setname], base, per, test_all, mk, min_train_periods=mt, keep_importance=imps[n])
            if "port" not in setname:
                FX[n] = dh.walk_forward(y, X_lin[setname], base, per, test_ex, mk, train_mask=notcov, min_train_periods=mt)
            pooled.append(n)
        for mname, mk in tree.items():
            n = f"pooled {mname}: {setname}"
            imps[n] = []
            FC[n] = dh.walk_forward(y, X_tree[setname], base, per, test_all, mk, min_train_periods=mt, keep_importance=imps[n])
            if "port" not in setname:
                FX[n] = dh.walk_forward(y, X_tree[setname], base, per, test_ex, mk, train_mask=notcov, min_train_periods=mt)
            pooled.append(n)

    # ---- choices frozen on the quarters before the holdout
    def miss(f, rows):
        r = rows & f.notna()
        return float((f[r] - actual[r]).abs().mean()) if r.any() else np.nan
    full_cov = ["by company: solo"] + [n for n in pooled if "port" not in n]
    full_name = min(full_cov, key=lambda n: miss(FC[n], in_pre))
    port_models = [n for n in pooled if "port" in n]
    port_best = min(port_models, key=lambda n: miss(FC[n], in_pre))
    port_rows = in_pre & FC[port_best].notna()

    # ---- 3. short-lead forecasters that may use peers' earlier reports
    Xp_lin = pd.concat([slope, D[["peer"]]], axis=1)
    Xp_tree = pd.concat([D[["crack", "peer"]], dum], axis=1)
    peers = {"peer no-fit (last margin + peers' average change)": (D[["peer"]], dh.no_fit),
             "peer ridge (own crack slope + peers)": (Xp_lin, lin["ridge"]),
             "peer forest (crack + peers + company)": (Xp_tree, tree["forest"])}
    for n, (X, mk) in peers.items():
        FC[n] = dh.walk_forward(y, X, base, per, test_all, mk, min_train_periods=16, fallback=FC[full_name])
        FX[n] = dh.walk_forward(y, X, base, per, test_ex, mk, train_mask=notcov, min_train_periods=16, fallback=FX[full_name])
    peer_name = min(peers, key=lambda n: miss(FC[n], in_pre))
    dh.frozen_choices(
        target="change in margin per barrel from the previous quarter; simple forecast = " + nname,
        tested=f"{test_all[0]} to {test_all[-1]}, holdout {hold[0]} to {hold[-1]}",
        full_lead_forecaster=f"{full_name} (miss before holdout {miss(FC[full_name], in_pre):.2f}; "
                             f"by-company solo {miss(FC['by company: solo'], in_pre):.2f})",
        peer_forecaster=f"{peer_name} (miss before holdout {miss(FC[peer_name], in_pre):.2f}); falls back on the full-lead forecaster for the first company to report",
        best_port_model=f"{port_best}: miss {miss(FC[port_best], port_rows):.2f} on its {int(port_rows.sum())} rows before the holdout, "
                        f"against {miss(FC[full_name], port_rows):.2f} for the full-lead forecaster and "
                        f"{miss(FC['by company: solo'], port_rows):.2f} for solo on the same rows (reported, not named)",
        settings="ridge/lasso shrinkage searched inside each training window; tree depth 2; forest 200 trees depth 3; boosting 50 trees depth 2 rate 0.05",
        versions=f"{n_per_company} per-company fits, {len(pooled)} pooled, {len(peers)} peer = {n_per_company + len(pooled) + len(peers)}"
                 f" (most also refitted without 2020-23)")

    # ---- scoring
    def mask(ps):
        return per.isin(ps) & y.notna()
    eras = {"all tested": mask(test_all), "before holdout": mask(pre), "2019": mask([t for t in test_all if t[:4] == "2019"]),
            "2020-2023": mask([t for t in test_all if t[:4] in dh.COVID]),
            "2024-2026": mask([t for t in test_all if t[:4] >= "2024"]), "holdout": mask(hold)}
    eras_ex = {"without 2020-23 (refitted)": mask(test_ex), "without 2020-23, before holdout": mask([t for t in test_ex if t in pre])}
    if not dh.SHOW_HOLDOUT:
        eras = {k: v for k, v in eras.items() if k in ("before holdout", "2019", "2020-2023")}
        eras["2024 Q1-Q3"] = mask([t for t in pre if t[:4] == "2024"])
        eras_ex = {"without 2020-23, before holdout": eras_ex["without 2020-23, before holdout"]}
    simple = {"simple: same as last quarter": p["prev"], "simple: same as a year ago": p["year_ago_margin"]}
    show = {k: v for k, v in FC.items() if k not in per_company_names}
    S = pd.concat([dh.summarise({**simple, **show}, actual, naive, eras, co),
                   dh.summarise({**simple, **{k: v for k, v in FX.items() if k not in per_company_names}}, actual, naive, eras_ex, co)])
    # the solo forecaster's miss on exactly the rows each forecaster has (fair comparison for short histories)
    solo = FC["by company: solo"]
    solo_x = FX["by company: solo"]
    same = []
    for _, r in S.iterrows():
        src, s0 = (FX, solo_x) if r["era"] in eras_ex else (FC, solo)
        f = {**simple, **src}[r["forecaster"]]
        rows = {**eras, **eras_ex}[r["era"]] & f.notna() & ((co == r["group"]) if r["group"] != "ALL" else True)
        sc = dh.score(s0, actual, naive, rows)
        same.append((sc["avg_miss"], sc["wins"]) if sc else (np.nan, np.nan))
    S["solo_miss_same_rows"], S["solo_wins_same_rows"] = zip(*same)
    S["named"] = S["forecaster"].map({full_name: "full lead", peer_name: "peer (short lead)"}).fillna("")
    S.to_csv(HERE / "summary.csv", index=False)

    order = [*eras, *eras_ex]
    print("\nALL COMPANIES: wins/rows, average miss ($/bbl), direction (share right side of the simple forecast)")
    print(dh.wide(S, "ALL", order).to_string())
    key = ["simple: same as last quarter", "by company: solo", "by company: nofit", "by company: conv ridge",
           *[f"by company: crack+{a} ridge" for a in ALT], full_name, port_best, peer_name]
    key = list(dict.fromkeys(key))
    for c in companies:
        print(f"\n{c}")
        print(dh.wide(S[S["forecaster"].isin(key)], c, order).reindex(key).to_string())
    print("\nSolo's miss on the same rows, for the short-history forecasters (ALL companies)")
    sh = S[(S["group"] == "ALL") & S["forecaster"].str.contains("port|heat|util")]
    print(sh[["forecaster", "era", "n", "wins", "avg_miss", "solo_wins_same_rows", "solo_miss_same_rows", "direction"]].to_string(index=False))
    print("\nBig-move quarters (top third by size of the actual change), ALL companies")
    bm = S[(S["group"] == "ALL") & S["forecaster"].isin(key)]
    print(bm[["forecaster", "era", "big_n", "big_wins", "big_miss", "big_miss_simple", "big_direction"]].to_string(index=False))

    out = pd.concat([p[["company", "period_end", "release_date", "margin"]], pd.DataFrame({k: FC[k] for k in key if k in FC})], axis=1)
    out = out[per.isin(test_all if dh.SHOW_HOLDOUT else pre)]
    out.round(2).to_csv(HERE / "forecasts.csv", index=False)

    # ---- which inputs the pooled models used
    rec = []
    for n, lst in imps.items():
        lst = [x for x in lst if dh.SHOW_HOLDOUT or x[0] in pre]
        if not lst:
            continue
        avg = pd.DataFrame([x[1] for x in lst]).mean()
        grp = {"crack (all company slopes / crack)": avg[[i for i in avg.index if i.startswith("crack_") or i == "crack"]].sum(),
               "company 0/1 columns": avg[[i for i in avg.index if i.startswith("is_")]].sum()}
        for i in ("cracklag", "bw", "util", "heat", "port"):
            if i in avg.index:
                grp[i] = avg[i]
        rec.append({"model": n, **{k: round(float(v), 3) for k, v in grp.items()}})
    imp = pd.DataFrame(rec)
    imp.to_csv(HERE / "importance.csv", index=False)
    print("\nShare of each pooled model's weight by input (average over training windows)")
    print(imp.to_string(index=False))

    # ---- timeline: the forecast as it stood 30, 14 and 3 days before each release
    tl = []
    for h in (60, 30, 14, 3):
        _, Dh = F.build(p, daily, days_before=h)
        Dh["peer"], npeer = peer_change(p, days_before=h)
        Xl, Xt, slope_h, dum_h = design(p, Dh, companies)
        f_solo = pd.concat([dh.walk_forward(y, D[["crack"]].where(co == c), base, per, test_all, dh.ols,
                                            X_pred=Dh[["crack"]].where(co == c)) for c in companies], axis=1).bfill(axis=1).iloc[:, 0]
        cand = {"by company: solo": f_solo}
        if full_name != "by company: solo":
            setname = full_name.split(": ")[1] if ": " in full_name else None
            mname = full_name.split()[1].rstrip(":")
            if mname in lin and setname in Xl:
                cand[full_name] = dh.walk_forward(y, X_lin[setname], base, per, test_all, lin[mname], min_train_periods=16, X_pred=Xl[setname])
            elif mname in tree and setname in Xt:
                cand[full_name] = dh.walk_forward(y, X_tree[setname], base, per, test_all, tree[mname], min_train_periods=16, X_pred=Xt[setname])
            elif full_name.startswith("pooled solo"):
                cand[full_name] = dh.walk_forward(y, D[["crack"]], base, per, test_all, dh.ols, min_train_periods=16, X_pred=Dh[["crack"]])
        Xtrain, mk = peers[peer_name]
        Xpred = {"peer no": Dh[["peer"]], "peer ri": pd.concat([slope_h, Dh[["peer"]]], axis=1),
                 "peer fo": pd.concat([Dh[["crack", "peer"]], dum_h], axis=1)}[peer_name[:7]]
        cand[peer_name] = dh.walk_forward(y, Xtrain, base, per, test_all, mk, min_train_periods=16, X_pred=Xpred,
                                          fallback=cand.get(full_name, f_solo))
        for n, f in cand.items():
            for era in [e for e in ("before holdout", "holdout", "all tested") if e in eras]:
                sc = dh.score(f, actual, naive, eras[era])
                tl.append({"days_before_release": h, "forecaster": n, "era": era, **sc,
                           "rows_with_a_peer": int((npeer[eras[era]] > 0).sum())})
    for n in dict.fromkeys(["by company: solo", full_name, peer_name]):
        for era in [e for e in ("before holdout", "holdout", "all tested") if e in eras]:
            tl.append({"days_before_release": 0, "forecaster": n, "era": era, **dh.score(FC[n], actual, naive, eras[era]),
                       "rows_with_a_peer": int((p["n_peers_before"][eras[era]] > 0).sum())})
    tl = pd.DataFrame(tl)
    tl.to_csv(HERE / "timeline.csv", index=False)
    print("\nTimeline: forecast as it stood N days before the release (0 = everything public the day before)")
    print(tl[["days_before_release", "forecaster", "era", "n", "wins", "avg_miss", "avg_miss_simple", "direction", "rows_with_a_peer"]].to_string(index=False))


if __name__ == "__main__":
    main()
