"""Turn the review downloads into one table per company, figure and quarter (studies/f_steam_players).

Reads   apps.csv, reviews_addons.csv, data/signals/reviews/hist_<appid>.json,
        panel.csv (ONLY its date columns and the list of quarters; the reported figures are
        not read here, so this script and its outputs can be opened freely before the freeze)
Writes  reviews_monthly.csv      one row per app and month: positive and negative reviews
        reviews_app_checks.csv   one row per app: rollup type, first and last month, totals, problems
        reviews_spikes.csv       one-month spikes and review bombs in the newest six full months
        reviews_panel.csv        one row per company, figure and quarter: review counts in each
                                 window, and the date each window was public

Words. "Review" = a thumbs-up or thumbs-down a Steam user leaves on a store page; only accounts
that own the app (or, for a free game, have played it) can leave one, so the count is a rough
proxy for copies sold. "Add-on" = downloadable content (DLC) sold separately; its reviews sit on
its own app id. "Review bomb" = a burst of negative reviews posted in protest, not after a purchase.

How the histogram is handled
  - Dates are the start of each month (UTC). The current part-month (November 2026) is dropped.
  - Young apps come as WEEKLY rollups: each week is split between the months it touches in
    proportion to its days (an approximation), and days after the last full month are dropped.
  - Months with no row are zero once the app has its first review; before that they are zero too
    (the app was not on sale), so a company total is the sum over the apps that existed.
  - Positive and negative are kept apart: "tot" = positive + negative, "pos" = positive only.
  - "base" = the games in apps.csv; "all" = the games plus their add-ons (Paradox, CD Projekt, 11 bit).
  - An app bought by the company later (include_from in apps.csv) counts from that month, with its add-ons.
  - The histogram is AS OF THE DOWNLOAD DAY: reviews deleted since, or left by accounts since
    removed, are gone, so old months may be slightly lower than what was visible at the time (unverified).

Windows for a quarter
  ""     the three months of the quarter (public the day after the quarter ends)
  "_2m"  the first two months (public on the first day of the third month)
  "_qp"  "quarter plus": the quarter and ONE more month, if that month ended at least 14 days
         before the company's results; otherwise the same as the quarter. Stored as reviews per
         month so quarters with three and four months can be compared. Whole months only, because
         the histogram gives days only for the last 30 days.
  "_s1", "_s2"  the three-month window moved one or two months later (delay check only)
  "_adj" the quarter with spike months replaced by the app's median of its previous six months
         (only for spikes flagged in the newest six full months; used for the live range)

Run:  .venv/Scripts/python -I studies/f_steam_players/build_review_panel.py
"""
import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                       # -I leaves the script's folder off the path
from build_panel import TARGETS  # noqa: E402  (company, figure, role, currency, app ids or None)

RAW = os.path.join(HERE, "data", "signals", "reviews")
LAST_FULL_MONTH = "2026-10"                    # downloads ran 22 to 23 November 2026
LIVE_QUARTER = "2026-09-30"
LIVE_DUE = {"cdprojekt": "2026-11-24", "11bit": "2026-11-25"}     # results dates announced by the companies
SPIKE_MONTHS = 6                               # newest full months checked for spikes
BIG_APP = 5000                                 # "large" app: at least this many reviews in its life


def month_of(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m")


def read_hist(appid):
    """-> (rollup_type, {month: [up, down]}) or (None, None) if the file is missing."""
    p = os.path.join(RAW, "hist_%s.json" % appid)
    if not os.path.exists(p):
        return None, None
    r = json.load(open(p, encoding="utf-8"))["results"]
    kind = r.get("rollup_type", "")
    out = {}
    for x in r.get("rollups", []) or []:
        up, down = float(x.get("recommendations_up", 0)), float(x.get("recommendations_down", 0))
        if kind == "week":                      # split the week by days between the months it touches
            d0 = dt.datetime.fromtimestamp(x["date"], dt.timezone.utc)
            for k in range(7):
                m = (d0 + dt.timedelta(days=k)).strftime("%Y-%m")
                o = out.setdefault(m, [0.0, 0.0])
                o[0] += up / 7
                o[1] += down / 7
        else:
            o = out.setdefault(month_of(x["date"]), [0.0, 0.0])
            o[0] += up
            o[1] += down
    return kind, {m: v for m, v in out.items() if m <= LAST_FULL_MONTH}


def add_months(m, k):
    p = pd.Period(m, freq="M") + k
    return p.strftime("%Y-%m")


def main():
    apps = pd.read_csv(os.path.join(HERE, "apps.csv"), dtype=str).fillna("")
    addons = pd.read_csv(os.path.join(HERE, "reviews_addons.csv"), dtype=str).fillna("")
    inc = dict(zip(apps.appid, apps.include_from))
    title = dict(zip(apps.appid, apps.title))
    units = [(a.company, a.appid, a.appid, "base") for a in apps.itertuples()] + \
            [(a.company, a.addon_appid, a.parent_appid, "addon") for a in addons.itertuples()]
    recs, checks = [], []
    for comp, appid, parent, kind in units:
        rt, hist = read_hist(appid)
        ck = {"company": comp, "appid": appid, "parent_appid": parent, "kind": kind,
              "title": title.get(appid, "add-on of " + title.get(parent, parent))}
        if hist is None:
            checks.append({**ck, "problem": "histogram not downloaded"})
            continue
        months = sorted(hist)
        ck.update({"rollup_type": rt, "first_month": months[0] if months else "",
                   "last_month": months[-1] if months else "", "months_with_reviews": len(months),
                   "positive": round(sum(v[0] for v in hist.values())),
                   "negative": round(sum(v[1] for v in hist.values())),
                   "problem": "" if months else "no reviews"})
        checks.append(ck)
        for m in months:
            if inc.get(parent) and m < inc[parent]:
                continue
            recs.append({"company": comp, "appid": appid, "parent_appid": parent, "kind": kind,
                         "month": m, "up": hist[m][0], "down": hist[m][1]})
    rm = pd.DataFrame(recs)
    ck = pd.DataFrame(checks)
    ck.to_csv(os.path.join(HERE, "reviews_app_checks.csv"), index=False)

    # ------------------------------------------------ spikes in the newest months of large apps
    rm["up_adj"], rm["down_adj"] = rm["up"], rm["down"]
    newest = [add_months(LAST_FULL_MONTH, -k) for k in range(SPIKE_MONTHS)]
    life = rm.groupby("appid")[["up", "down"]].sum().sum(axis=1)
    spikes = []
    for appid, g in rm.groupby("appid"):
        if life[appid] < BIG_APP:
            continue
        s = g.set_index("month")
        first = s.index.min()
        for m in sorted(newest):
            if m not in s.index:
                continue
            prior = [add_months(m, -k) for k in range(1, 7)]
            if prior[-1] < first:
                continue                               # younger than six months: a launch, not a spike
            pu = np.median([s.up.get(x, 0.0) for x in prior])
            pdn = np.median([s.down.get(x, 0.0) for x in prior])
            up, down = s.up[m], s.down[m]
            what = []
            if up + down >= 300 and up + down > 3 * (pu + pdn):
                what.append("total reviews %.1f times the median of the previous six months" % ((up + down) / max(pu + pdn, 1)))
            if down >= 200 and down > 3 * pdn and down > up:
                what.append("review bomb: more negative than positive reviews")
            if what:
                spikes.append({"company": g.company.iloc[0], "appid": appid, "kind": g.kind.iloc[0],
                               "title": title.get(appid, "add-on of " + title.get(g.parent_appid.iloc[0], "")),
                               "month": m, "positive": round(up), "negative": round(down),
                               "prior6_median_positive": round(pu), "prior6_median_negative": round(pdn),
                               "what": "; ".join(what)})
                i = (rm.appid == appid) & (rm.month == m)
                rm.loc[i, "up_adj"], rm.loc[i, "down_adj"] = min(up, pu) if up > 3 * pu else up, min(down, pdn) if down > 3 * pdn else down
    pd.DataFrame(spikes, columns=["company", "appid", "kind", "title", "month", "positive", "negative",
                                  "prior6_median_positive", "prior6_median_negative", "what"]
                 ).to_csv(os.path.join(HERE, "reviews_spikes.csv"), index=False)
    rm.round(2).to_csv(os.path.join(HERE, "reviews_monthly.csv"), index=False)

    # ------------------------------------------------ company totals by month
    def monthly(g):
        """DataFrame indexed by month with tot_all, pos_all, tot_base, pos_base (+ _adj of the 'all' pair)."""
        if not len(g):
            return pd.DataFrame()
        b = g[g.kind == "base"]
        idx = pd.period_range(g.month.min(), LAST_FULL_MONTH, freq="M").strftime("%Y-%m")
        o = pd.DataFrame(index=idx)
        o["pos_all"] = g.groupby("month").up.sum()
        o["tot_all"] = g.groupby("month").up.sum() + g.groupby("month").down.sum()
        o["pos_base"] = b.groupby("month").up.sum()
        o["tot_base"] = b.groupby("month").up.sum() + b.groupby("month").down.sum()
        o["pos_all_adj"] = g.groupby("month").up_adj.sum()
        o["tot_all_adj"] = g.groupby("month").up_adj.sum() + g.groupby("month").down_adj.sum()
        return o.fillna(0.0)

    SER = ["tot_all", "pos_all", "tot_base", "pos_base"]
    pan = pd.read_csv(os.path.join(HERE, "panel.csv"), dtype=str,
                      usecols=["company", "figure", "role", "period_end", "release_date", "figure_first_public"])
    out = []
    for comp, fig, role, cur, only in TARGETS:
        g = rm[rm.company == comp]
        if only:
            g = g[g.parent_appid.isin(only)]
        M = monthly(g)
        p = pan[(pan.company == comp) & (pan.figure == fig)].set_index("period_end")
        if not len(p) or not len(M):
            continue
        last = max(p.index.max(), LIVE_QUARTER if comp in LIVE_DUE and role == "primary" else "")
        for pe in pd.date_range(p.index.min(), last, freq="QE").strftime("%Y-%m-%d"):
            q = [add_months(pe[:7], -2), add_months(pe[:7], -1), pe[:7]]
            fp = ""
            if pe in p.index:
                fp = p.loc[pe, "figure_first_public"] if isinstance(p.loc[pe, "figure_first_public"], str) else ""
            elif pe == LIVE_QUARTER:
                fp = LIVE_DUE[comp]
            row = {"company": comp, "figure": fig, "period_end": pe, "results_date_used": fp[:10]}

            def win(ms, col):
                if not all(m in M.index for m in ms):
                    return np.nan
                return float(M.loc[ms, col].sum())
            extra = add_months(pe[:7], 1)
            use_extra = False
            if fp and extra <= LAST_FULL_MONTH:
                month_public = pd.Timestamp(add_months(extra, 1) + "-01")          # day after the extra month ends
                use_extra = month_public <= pd.Timestamp(fp[:10]) - pd.Timedelta(days=14)
            for s in SER:
                row[s] = win(q, s)
                row[s + "_2m"] = win(q[:2], s)
                row[s + "_qp"] = (win(q + [extra], s) / 4 if use_extra else win(q, s) / 3) if fp else np.nan
                row[s + "_s1"] = win([add_months(m, 1) for m in q], s)
                row[s + "_s2"] = win([add_months(m, 2) for m in q], s)
            row["tot_all_adj"], row["pos_all_adj"] = win(q, "tot_all_adj"), win(q, "pos_all_adj")
            row["qp_months"] = (4 if use_extra else 3) if fp else np.nan
            row["rev_public_3m"] = str((pd.Timestamp(pe) + pd.Timedelta(days=1)).date())
            row["rev_public_2m"] = q[2] + "-01"
            row["rev_public_qp"] = (add_months(extra, 1) + "-01") if use_extra else row["rev_public_3m"]
            row["apps_with_reviews"] = int(g[g.month.isin(q)].appid.nunique())
            out.append(row)
    P = pd.DataFrame(out)
    P.round(2).to_csv(os.path.join(HERE, "reviews_panel.csv"), index=False)

    print("apps with a histogram: %d of %d | no reviews: %d | not downloaded: %d"
          % (int((ck.problem.fillna("") != "histogram not downloaded").sum()), len(ck),
             int((ck.problem == "no reviews").sum()), int((ck.problem == "histogram not downloaded").sum())))
    print("rollup types:", ck.rollup_type.value_counts(dropna=False).to_dict())
    print("monthly rows", len(rm), "| panel rows", len(P), "| spikes flagged", len(spikes))
    print(ck.groupby(["company", "kind"]).agg(apps=("appid", "count"), positive=("positive", "sum"),
                                              negative=("negative", "sum")).to_string())
    if spikes:
        print(pd.DataFrame(spikes).to_string(index=False))


if __name__ == "__main__":
    main()
