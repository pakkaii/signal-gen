"""Boeing deep test: do deliveries by model, weighted by price, forecast the revenue of the
Commercial Airplanes segment (BCA)?

Reads   data/sec/*_ex99.htm            Boeing's earnings press releases (8-K exhibit 99.1), get_data.py
        data/deliveries_release_links.csv   dates of the quarterly deliveries press releases
        scope_changes.csv              quarters flagged as distorted, fixed before any modelling
        ../c_airbus/features.csv       Airbus quarterly deliveries (the cross-check input)
Writes  reported.csv, deliveries.csv, features.csv, deep_summary.csv, deep_forecasts.csv

Run:  .venv/Scripts/python -I studies/c_boeing/analyse.py --no-holdout     (while developing)
      .venv/Scripts/python -I studies/c_boeing/analyse.py                  (scores the holdout, once)

Design mirrors studies/c_airbus (growth on the year-earlier comparative printed in the same
release; fixed list-price weights; no-fit forecasters first). Every forecast for a quarter uses
only figures public before that quarter's earnings release.
"""
import csv
import html
import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import deep_helpers as dh   # noqa: E402

DATA = HERE / "data"
SHOW = dh.SHOW_HOLDOUT
MODELS = ["737", "747", "767", "777", "787"]

# Fixed relative prices: Boeing's last published list prices (2019, USD million; Boeing stopped
# publishing them after that), simple average of the variants delivered in the period, as in the
# Airbus test. Only the ratios matter. 747 and 767 figures were checked against the copies quoted
# on Wikipedia from Boeing's "About Boeing Commercial Airplanes: Prices" page; the others are typed
# from the same 2019 list and were not machine-checked.
LIST = {
    "737": (99.7 + 121.6 + 128.9 + 134.9) / 4,      # MAX 7, MAX 8, MAX 9, MAX 10
    "747": (418.4 + 419.2) / 2,                     # 747-8, 747-8 Freighter
    "767": (217.9 + 220.3) / 2,                     # 767-300ER, 767-300 Freighter
    "777": (375.5 + 352.3) / 2,                     # 777-300ER, 777 Freighter
    "787": (248.3 + 292.5 + 338.4) / 3,             # 787-8, 787-9, 787-10
}
WEIGHT = {m: v / LIST["737"] for m, v in LIST.items()}
DASH = {"—", "–", "-", "�", "\x97", "\x96"}
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


# ---------------------------------------------------------------- reading the releases
def table_rows(path):
    raw = path.read_bytes()
    try:
        s = raw.decode("utf-8")
    except UnicodeDecodeError:
        s = raw.decode("cp1252", "replace")
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", s, flags=re.S | re.I):
        cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)]
        cells = [c for c in cells if c not in ("", "$", ")", "%")]
        if cells:
            out.append(cells)
    return out


def nums(cells):
    """Numbers in a table row. Cells in brackets (aircraft on operating lease, a note, not a
    count) are dropped; a dash is zero."""
    v = []
    for c in cells:
        if c.startswith("("):
            continue
        if c in DASH:
            v.append(0.0)
            continue
        c = c.replace("$", "").replace(",", "")
        if re.fullmatch(r"\d+(\.\d+)?", c):
            v.append(float(c))
    return v


def quarter_before(date):
    d = pd.Timestamp(date)
    q = (d - pd.offsets.QuarterEnd(1))
    return q.strftime("%Y-%m-%d")


def parse_releases():
    urls = {r["filing_date"]: r["exhibit_url"] for r in json.loads((DATA / "earnings_filings.json").read_text())}
    rec = {}
    for f in sorted((DATA / "sec").glob("*_ex99.htm")):
        date = f.name[:10]
        R = table_rows(f)
        start = [i for i, r in enumerate(R) if r[0] == "Deliveries" and len(r) > 1 and "ended" in r[1]]
        if not start:
            continue                                    # a pre-announcement, not an earnings release
        pe = quarter_before(date)
        q1 = pe[5:7] == "03"
        cur, prior, ytd = {}, {}, {}
        for r in R[start[0]:start[0] + 12]:
            key = r[0].rstrip("*")
            if key in MODELS or key == "Total":
                v = nums(r[1:])
                if q1:
                    cur[key], prior[key] = v[0], (v[1] if len(v) > 1 else 0.0)
                else:
                    assert len(v) == 4, (date, r)
                    ytd[key], cur[key], prior[key] = v[0], v[2], v[3]
        for d in (cur, prior):
            for m in MODELS:
                d.setdefault(m, 0.0)
            assert abs(sum(d[m] for m in MODELS) - d["Total"]) < 0.5, (date, d)
        rev = next(nums(r[1:]) for r in R if r[0] == "Commercial Airplanes" and len(r) > 2
                   and r[1].startswith("$") and nums(r[1:]) and nums(r[1:])[0] > 1000)
        rev_cur, rev_prior = (rev[0], rev[1]) if q1 else (rev[2], rev[3])
        rec[pe] = {"release_date": date, "url": urls[date], "cur": cur, "prior": prior,
                   "rev": rev_cur, "rev_prior": rev_prior, "rev_ytd": rev[0], "ytd": ytd}
    return rec


def build():
    rec = parse_releases()
    idx = sorted(rec)
    # cross-checks: year-to-date figures must equal the sum of the quarters read
    for pe in idx:
        k = int(pe[5:7]) // 3
        prev = [f"{pe[:4]}-{QEND[j]}" for j in range(1, k)]
        if k > 1 and all(p in rec for p in prev):
            s = sum(rec[p]["cur"]["Total"] for p in prev) + rec[pe]["cur"]["Total"]
            assert abs(s - rec[pe]["ytd"]["Total"]) < 0.5, ("deliveries do not add up", pe)
            sr = sum(rec[p]["rev"] for p in prev) + rec[pe]["rev"]
            if abs(sr - rec[pe]["rev_ytd"]) > 2:
                print(f"note: {pe} year-to-date revenue {rec[pe]['rev_ytd']:.0f} differs from the sum of quarters {sr:.0f}"
                      " (earlier quarters restated)")
    q = pd.DataFrame({"rev": {p: rec[p]["rev"] for p in idx}, "rev_prior": {p: rec[p]["rev_prior"] for p in idx},
                      "release_date": {p: rec[p]["release_date"] for p in idx},
                      "url": {p: rec[p]["url"] for p in idx}})
    d = pd.DataFrame({p: rec[p]["cur"] for p in idx}).T[MODELS + ["Total"]]
    # the four quarters before the first release come from the comparative columns a year later
    early = {}
    for p in idx:
        pp = f"{int(p[:4]) - 1}{p[4:]}"
        if pp not in rec:
            early[pp] = rec[p]["prior"]
    d_all = pd.concat([pd.DataFrame(early).T[MODELS + ["Total"]], d]).sort_index()
    rev_all = pd.concat([pd.Series({f"{int(p[:4]) - 1}{p[4:]}": rec[p]["rev_prior"] for p in idx
                                    if f"{int(p[:4]) - 1}{p[4:]}" not in rec}), q.rev]).sort_index()
    return q, d, d_all, rev_all, rec


def deliveries_dates(idx):
    """Date each quarter's deliveries release came out (investor-site news list). Where the list
    has no entry, the date is estimated as quarter end plus the median gap, and marked."""
    rows = list(csv.DictReader(open(DATA / "deliveries_release_links.csv", encoding="utf-8")))
    found = {}
    for r in rows:
        if re.search(r"quarter.deliveries", r["headline"], re.I):
            found[quarter_before(r["release_date"])] = (r["release_date"], r["url"])
    gaps = [(pd.Timestamp(v[0]) - pd.Timestamp(k)).days for k, v in found.items()]
    med = int(np.median(gaps))
    out = {}
    for p in idx:
        if p in found:
            out[p] = (*found[p], False)
        else:
            out[p] = ((pd.Timestamp(p) + pd.Timedelta(days=med)).strftime("%Y-%m-%d"), "", True)
    return out, med


def airbus_count():
    f = HERE.parent / "c_airbus" / "features.csv"
    if not f.exists():
        return pd.Series(dtype=float)
    a = pd.read_csv(f, index_col="period_end")
    return a["deliv"]


# ---------------------------------------------------------------- main
def main():
    pd.set_option("display.width", 250)
    q, d, d_all, rev_all, rec = build()
    idx = list(q.index)
    periods = pd.Series(idx, index=idx)
    dd, med_gap = deliveries_dates(idx)

    # ---- files: reported.csv, deliveries.csv
    with open(HERE / "reported.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period_end", "reported_value", "release_date", "source_url", "note", "year_ago_comparative_same_release"])
        for p in idx:
            w.writerow([p, q.rev[p], q.release_date[p], q.url[p],
                        "Commercial Airplanes segment revenue, USD million, quarter, from the earnings release (8-K exhibit 99.1)",
                        q.rev_prior[p]])
    with open(HERE / "deliveries.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period_end", "model", "deliveries", "first_public_date", "date_estimated",
                    "deliveries_release_url", "figure_read_from_url", "note"])
        for p in d_all.index:
            for m in MODELS:
                if p in dd:
                    w.writerow([p, m, int(d_all.loc[p, m]), dd[p][0], dd[p][2], dd[p][1], q.url[p],
                                "count as printed in the earnings release for the quarter"])
                else:
                    src = f"{int(p[:4]) + 1}{p[4:]}"
                    w.writerow([p, m, int(d_all.loc[p, m]), "", "", "", q.url[src],
                                "comparative column of the release a year later; used only as the year-ago base"])

    # ---- signal
    W_all = sum(d_all[m] * WEIGHT[m] for m in MODELS)
    C_all = d_all["Total"]
    W, C = W_all.reindex(idx), C_all.reindex(idx)
    rev, prior = q.rev, q.rev_prior
    scope = pd.read_csv(HERE / "scope_changes.csv", dtype=str)
    flagged = pd.Series([p in set(scope[scope.exclude == "1"].period_end) for p in idx], index=idx)
    notcov = dh.not_covid(periods)

    ratio_all = rev_all / W_all                      # revenue per weighted delivery (USD m per 737-equivalent)
    ratio_c_all = rev_all / C_all
    lag = lambda s, k: s.shift(k).reindex(idx)       # noqa: E731

    # ---- lead
    dpub = pd.to_datetime(pd.Series({p: dd[p][0] for p in idx}))
    rel = pd.to_datetime(q.release_date)
    lead = (rel - dpub).dt.days
    est = pd.Series({p: dd[p][2] for p in idx})
    print(f"quarters read: {idx[0]}..{idx[-1]} ({len(idx)}); deliveries release dates found for {int((~est).sum())},"
          f" estimated for {int(est.sum())} ({', '.join(est[est].index)})")
    print(f"deliveries release: median {med_gap} days after quarter end (range "
          f"{int((dpub - pd.to_datetime(periods)).dt.days[~est].min())} to {int((dpub - pd.to_datetime(periods)).dt.days[~est].max())})")
    print(f"lead (earnings release minus deliveries release), days: median {lead.median():.0f}, min {lead.min()}, max {lead.max()};"
          f" Q1-Q3 median {lead[~periods.str[5:7].eq('12')].median():.0f}, Q4 median {lead[periods.str[5:7].eq('12')].median():.0f};"
          f" last 8 quarters median {lead.iloc[-8:].median():.0f}")
    print(f"earnings release: median {(rel - pd.to_datetime(periods)).dt.days.median():.0f} days after quarter end")

    # ---- holdout split
    tested = idx[1:]                                 # every forecaster needs last quarter or last year, both exist from the second quarter read
    pre, hold = dh.split_holdout(tested)
    is_pre, is_hold = periods.isin(pre), periods.isin(hold)
    shown = periods.isin(tested) if SHOW else is_pre

    # ---- first check: how steady is revenue per weighted delivery?
    print("\nFIRST CHECK: revenue per weighted delivery (USD million per 737-equivalent)")
    r = ratio_all.reindex(idx)
    rc = ratio_c_all.reindex(idx)
    qq = np.log(r / r.shift(1)).abs()
    qq_c = np.log(rc / rc.shift(1)).abs()
    yy = np.log(r / lag(ratio_all, 4)).abs()
    g_yoy = np.log(rev / prior).abs()
    g_qoq = np.log(rev / rev.shift(1)).abs()
    pair_ok = ~flagged & ~flagged.shift(1, fill_value=False)
    yr_ok = ~flagged & ~pd.Series([f"{int(p[:4]) - 1}{p[4:]}" in set(scope[scope.exclude == "1"].period_end) for p in idx], index=idx)
    lim = shown
    steady = {}
    for name, m in (("all quarters", lim), ("unflagged pairs only", lim & pair_ok), ("flagged involved", lim & ~pair_ok),
                    ("before the grounding (to 2018)", lim & (periods < "2019")), ("2024 on, unflagged", lim & pair_ok & (periods >= "2024"))):
        steady[name] = {"n": int((m & qq.notna()).sum()),
                        "ratio q/q move, median %": round(100 * qq[m].median(), 1),
                        "ratio q/q move, mean %": round(100 * qq[m].mean(), 1),
                        "unweighted ratio q/q, median %": round(100 * qq_c[m].median(), 1),
                        "revenue q/q move, median %": round(100 * g_qoq[m].median(), 1)}
    print(pd.DataFrame(steady).T.to_string())
    yv = {}
    for name, m in (("all quarters", lim), ("neither year flagged", lim & yr_ok), ("a flagged year involved", lim & ~yr_ok)):
        yv[name] = {"n": int(m.sum()), "ratio y/y move, median %": round(100 * yy[m].median(), 1),
                    "revenue y/y growth (size), median %": round(100 * g_yoy[m].median(), 1)}
    print(pd.DataFrame(yv).T.to_string())
    by_year = r[lim].groupby(periods[lim].str[:4]).mean().round(1)
    print("ratio by year (drift):", by_year.to_dict())
    clean_r = r[lim & ~flagged]
    yrs = (pd.to_datetime(clean_r.index) - pd.Timestamp(clean_r.index[0])).days / 365.25
    slope = np.polyfit(yrs, np.log(clean_r.values), 1)[0]
    print(f"drift of the ratio over unflagged quarters: {100 * slope:+.1f}% a year")
    smooth_default = qq[is_pre & pair_ok].median() > 0.05
    print(f"median quarterly move of the ratio before the holdout, unflagged: {100 * qq[is_pre & pair_ok].median():.1f}%"
          f" -> default no-fit forecaster: {'four-quarter average ratio (moves more than 5%)' if smooth_default else 'last quarter ratio (solo)'}")

    # ---- simple forecasts
    simple = {"simple: same as a year ago": prior, "simple: same as last quarter": rev.shift(1)}
    hname, naive, hmiss = dh.harder_naive(rev, simple, is_pre & ~flagged)
    _, _, hmiss_all = dh.harder_naive(rev, simple, is_pre)
    print(f"\nsimple forecasts, average miss before the holdout: unflagged {({k: round(v) for k, v in hmiss.items()})};"
          f" all {({k: round(v) for k, v in hmiss_all.items()})} -> harder one (fixed): {hname}")

    # ---- inputs
    X = pd.DataFrame(index=idx)
    X["gW"] = np.log(W / lag(W_all, 4))
    X["gC"] = np.log(C / lag(C_all, 4))
    Wn_all = d_all["737"] * WEIGHT["737"]
    X["narrow"] = (Wn_all.reindex(idx) - lag(Wn_all, 4)) / lag(W_all, 4)
    X["wide"] = ((W_all - Wn_all).reindex(idx) - lag(W_all - Wn_all, 4)) / lag(W_all, 4)
    y = np.log(rev / prior)
    resid = y - X["gW"]
    X["prev_resid"] = resid.shift(1)                 # known: last quarter's earnings release
    ab = airbus_count()
    X["airbus_gC"] = np.log(ab / ab.shift(4)).reindex(idx)

    # ---- forecasters
    F = {}
    F["1 solo no-fit: weighted deliveries x last quarter's revenue per weighted delivery"] = W * lag(ratio_all, 1)
    r4 = (rev_all.rolling(4).sum() / W_all.rolling(4).sum())
    F["2 no-fit: weighted deliveries x four-quarter average ratio"] = W * lag(r4, 1)
    F["3 no-fit: last year's revenue x growth of weighted deliveries"] = prior * W / lag(W_all, 4)
    F["4a count, no-fit: deliveries x last quarter's revenue per delivery"] = C * lag(ratio_c_all, 1)
    c4 = (rev_all.rolling(4).sum() / C_all.rolling(4).sum())
    F["4b count, no-fit: deliveries x four-quarter average revenue per delivery"] = C * lag(c4, 1)
    F["4c count, no-fit: last year's revenue x growth of deliveries"] = prior * C / lag(C_all, 4)
    # 5: the segment has held no services since 2017 (see write-up), so the 'steady services base' version does not
    #    apply; the protocol's drift-adjusted ratio is tested in its place: last year's ratio x its latest yearly trend
    F["5 no-fit, drift-adjusted: weighted deliveries x year-ago ratio x latest yearly change of the ratio"] = \
        W * lag(ratio_all, 4) * lag(ratio_all, 1) / lag(ratio_all, 5)
    zero = pd.Series(0.0, index=idx)
    Fex = {}

    def fit(name, cols, make, min_train):
        F[name] = prior * np.exp(dh.walk_forward(y, X[cols], zero, periods, tested, make, min_train_periods=min_train))
        Fex[name] = prior * np.exp(dh.walk_forward(y, X[cols], zero, periods, tested, make, train_mask=notcov & ~flagged,
                                                   min_train_periods=min_train))
    fit("S fitted: straight line on weighted-delivery growth (the Airbus 'solo')", ["gW"], dh.ols, 12)
    fit("6 fitted: weighted-delivery growth + Airbus delivery growth", ["gW", "airbus_gC"], dh.ols, 12)
    fit("7 ridge: weighted growth, wide-body part, last quarter's gap", ["gW", "wide", "prev_resid"],
        dh.linear_models()["ridge"], 24)
    if not SHOW:
        F = {k: v.where(~is_hold) for k, v in F.items()}
        Fex = {k: v.where(~is_hold) for k, v in Fex.items()}

    # ---- eras
    T = periods.isin(tested)
    eras = {"all tested": T, "outside 2020-23": T & notcov, "unflagged": T & ~flagged,
            "outside 2020-23 and unflagged": T & notcov & ~flagged,
            "before the grounding (2015-18)": T & (periods < "2019"),
            "2019-2023": T & (periods >= "2019") & (periods < "2024"), "2024 on": T & (periods >= "2024"),
            "2024 on, unflagged": T & (periods >= "2024") & ~flagged,
            "before holdout": is_pre, "before holdout, outside 2020-23 and unflagged": is_pre & notcov & ~flagged,
            "holdout (last 8)": is_hold, "holdout, unflagged": is_hold & ~flagged}
    if not SHOW:
        eras = {k: v & is_pre for k, v in eras.items() if not k.startswith("holdout") and "2024" not in k}
    allf = {**simple, **F}
    S = dh.summarise(allf, rev, naive, eras)
    S["unit"] = "USD million"
    to_g = lambda f: 100 * (f / prior - 1)           # noqa: E731
    Sg = dh.summarise({k: to_g(v) for k, v in allf.items()}, to_g(rev), to_g(naive), eras)
    Sg["unit"] = "points of year-on-year growth"
    Sx = dh.summarise(Fex, rev, naive, {k: v for k, v in eras.items() if "outside 2020-23 and unflagged" in k})
    Sx["forecaster"] = Sx["forecaster"] + " [refitted without 2020-23 and flagged]"
    Sx["unit"] = "USD million"

    # ---- name one forecaster before the holdout
    v1, v2 = "before holdout", "before holdout, outside 2020-23 and unflagged"
    def miss(name, era):
        row = S[(S.forecaster == name) & (S.era == era)]
        return float(row.avg_miss.iloc[0]) if len(row) and row.n.iloc[0] >= 12 else np.nan
    names = list(F)
    default = names[1] if smooth_default else names[0]
    named = default
    for k in names:
        if k == default or np.isnan(miss(k, v1)) or np.isnan(miss(k, v2)):
            continue
        if miss(k, v1) <= 0.95 * miss(named, v1) and miss(k, v2) <= 0.95 * miss(named, v2):
            named = k
    dh.frozen_choices(
        target="Commercial Airplanes revenue, USD million; growth is on the comparative printed in the same release",
        weights={m: round(w, 2) for m, w in WEIGHT.items()},
        harder_simple_forecast=hname,
        default_no_fit=default,
        NAMED_full_lead=named,
        named_miss_before_holdout={e: miss(named, e) for e in (v1, v2)},
        solo_miss_before_holdout={e: miss(names[0], e) for e in (v1, v2)},
        rule="a challenger replaces the default only if its miss is at least 5% smaller on both views before the holdout",
        fitted_models="least squares, at least 12 training quarters; ridge, 3 inputs, at least 24, shrinkage searched in each window",
        holdout=f"{hold[0]} to {hold[-1]}")
    S["named"] = S.forecaster.eq(named)
    Sg["named"] = Sg.forecaster.eq(named)
    Sx["named"] = False
    pd.concat([S, Sg, Sx]).to_csv(HERE / "deep_summary.csv", index=False)

    def show(Sm, title, cols):
        print(f"\n{title}  (cell: wins/quarters, average miss, d = share with the right direction)")
        w = dh.wide(Sm, eras=[c for c in cols if c in set(Sm.era)])
        w.index = [i[:62] for i in w.index]
        print(w.to_string())
    order1 = ["all tested", "outside 2020-23", "unflagged", "outside 2020-23 and unflagged", "before the grounding (2015-18)", "2019-2023"]
    order2 = ["2024 on", "2024 on, unflagged", "before holdout", "before holdout, outside 2020-23 and unflagged", "holdout (last 8)", "holdout, unflagged"]
    show(S, "REVENUE, USD million", order1)
    show(S, "REVENUE, USD million", order2)
    show(Sg, "REVENUE GROWTH, points", ["all tested", "outside 2020-23 and unflagged", "2024 on", "holdout (last 8)"])
    print("\nRefitted without 2020-23 and flagged quarters (fitted models only):")
    print(Sx[["forecaster", "era", "n", "wins", "avg_miss", "avg_miss_simple"]].to_string(index=False))
    big = S[S.era.isin(["all tested", "outside 2020-23 and unflagged", "holdout (last 8)"])]
    print("\nBig-move quarters (top third by distance of the actual from the simple forecast):")
    bb = big[["forecaster", "era", "big_n", "big_wins", "big_miss", "big_miss_simple", "big_direction"]].copy()
    bb["forecaster"] = bb.forecaster.str[:50]
    print(bb.to_string(index=False))

    # ---- features.csv and forecasts
    feats = pd.concat([q[["rev", "rev_prior"]], d.add_prefix("deliv_"), W.rename("weighted_deliveries").round(2),
                       r.rename("rev_per_weighted_delivery").round(2), y.rename("rev_growth_log").round(4),
                       X.add_prefix("in_").round(4), ab.reindex(idx).rename("airbus_deliveries")], axis=1)
    feats["flagged"] = flagged.astype(int)
    feats["public_boeing_deliveries"] = dpub.dt.strftime("%Y-%m-%d")
    feats["public_boeing_deliveries_estimated"] = est.astype(int)
    feats["public_airbus_deliveries_rule_qe_plus_9d"] = (pd.to_datetime(periods) + pd.Timedelta(days=9)).dt.strftime("%Y-%m-%d")
    feats["public_own_last_quarter"] = q.release_date.shift(1)
    feats["earnings_release"] = q.release_date
    feats["lead_days"] = lead
    feats.to_csv(HERE / "features.csv", index_label="period_end")
    out = pd.DataFrame({"actual": rev, **allf}).loc[tested if SHOW else pre].round(0)
    out.to_csv(HERE / "deep_forecasts.csv", index_label="period_end")

    # the other simple forecast as the yardstick (it can become the harder one once an unusual period ends)
    other = [k for k in simple if k != hname][0]
    So = dh.summarise({k: F[k] for k in dict.fromkeys([names[0], named])}, rev, simple[other], eras)
    print(f"\nSame forecasters judged against the other simple forecast ({other}):")
    print(So[["forecaster", "era", "n", "wins", "avg_miss", "avg_miss_simple"]].assign(forecaster=So.forecaster.str[:30]).to_string(index=False))

    print(f"\nVersions tried: {len(F)} forecasters ({len(F) - 3} no-fit, 3 fitted); the 3 fitted ones also refitted without"
          f" 2020-23 and flagged quarters = {len(F) + 3} runs. Nothing else was run.")
    if SHOW:
        cols = ["actual", hname, names[0], named]
        o = out.loc[hold, list(dict.fromkeys(cols))].copy()
        o.columns = [c[:28] for c in o.columns]
        o["flagged"] = flagged[hold].astype(int)
        o["W growth %"] = (100 * (np.exp(X.gW[hold]) - 1)).round(1)
        o["actual growth %"] = (100 * (rev / prior - 1))[hold].round(1)
        print("\nHoldout quarters:")
        print(o.to_string())


if __name__ == "__main__":
    main()
