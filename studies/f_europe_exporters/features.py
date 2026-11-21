"""Builds features.csv (one row per company, quarter and "days before release") and timing.csv (the Stage 0 table).

Run:  .venv/Scripts/python -I studies/f_europe_exporters/features.py

For each company and quarter, as things stood h days before the release (h = 60, 30, 14, 3):
  n_public / n_total   customs readings (months, or weeks for Mowi) of the quarter already public
  est_*                the public readings scaled up to a full quarter (average reading x number in the quarter)
  ratio_prev           reported figure / full-quarter customs, for the latest quarter both were known
  ratio_avg4           the average of the last four such ratios
  solo                 growth forecast: est_main x ratio_prev against the year-ago reported figure (nothing fitted)
  a_avg4, a_price      log adjustments that turn solo into the four-quarter-average-ratio and price-side versions
  recent_growth        growth of the latest three public months (13 weeks) on the same ones a year before (no ratio)
  y                    what the fitted models forecast: log(ratio this quarter / ratio_prev)
  d_dest, d_top, lag1, gap4, px   inputs to the fitted models (destination mix, own history, price or exchange rate)
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HORIZONS = (60, 30, 14, 3)
HAND_DAY = {"remy": 8, "novo": 10}       # by hand: French customs about the 8th, Statistics Denmark about the 10th of month M+2
PRICE_AS_SIGNAL = {"ferrari", "remy"}    # companies whose 'price' series replaces the main one (value for units, litres for value)


def main():
    P = pd.read_csv(HERE / "panel.csv", parse_dates=["period_end", "release_date"])
    S = pd.read_csv(HERE / "customs_sub.csv", parse_dates=["quarter_end", "public_date"])
    usd = pd.read_csv(HERE / "data" / "ecb_USD.csv")[["TIME_PERIOD", "OBS_VALUE"]]
    usd_q = usd.assign(q=pd.PeriodIndex(usd.TIME_PERIOD, freq="M").asfreq("Q").end_time.normalize()).groupby("q").OBS_VALUE.mean()
    rows, timing = [], []
    for co, p in P.groupby("company"):
        p = p.sort_values("period_end").reset_index(drop=True)
        s = S[S.company == co]
        ser = {k: g.sort_values("sub").reset_index(drop=True) for k, g in s.groupby("series")}
        main_s = ser["main"]
        full = {}                                   # quarter_end -> (full-quarter customs, date complete)
        for qe, g in main_s.groupby("quarter_end"):
            full[qe] = (g.value.sum(), g.public_date.max(), len(g))
        n_expected = int(pd.Series([v[2] for v in full.values()]).mode().iloc[0])
        ratio = {}                                  # quarter_end -> (ratio, date known)
        for _, r in p.iterrows():
            if r.period_end in full and full[r.period_end][2] >= n_expected - 1 and full[r.period_end][0] > 0:
                ratio[r.period_end] = (r.value / full[r.period_end][0], max(r.release_date, full[r.period_end][1]))
        step = 52 if co == "mowi" else 12
        k_recent = 13 if co == "mowi" else 3
        for _, r in p.iterrows():
            qe, rel = r.period_end, r.release_date
            if pd.isna(rel):
                continue
            ya = r.value / (1 + r.growth / 100) if pd.notna(r.growth) else np.nan
            for h in HORIZONS:
                asof = rel - pd.Timedelta(days=h)
                out = {"company": co, "period_end": qe, "release_date": rel, "h": h, "asof": asof, "value": r.value, "growth": r.growth, "scope": r.scope}
                est = {}
                for k, g in ser.items():
                    gq = g[g.quarter_end == qe]
                    pub = gq[gq.public_date <= asof]
                    n_tot = max(len(gq), n_expected) if k != "price" or co != "mowi" else len(gq)
                    if k == "price" and co == "mowi":
                        est[k] = pub.value.mean() if len(pub) else np.nan
                    else:
                        est[k] = pub.value.mean() * n_expected if len(pub) else np.nan
                    if k == "main":
                        out.update(n_public=len(pub), n_total=n_expected, last_public=pub.public_date.max() if len(pub) else pd.NaT,
                                   last_sub_public=gq.public_date.max() if len(gq) >= n_expected - 1 else pd.NaT)
                        # by hand (a faster national site, where one was found)
                        if co in HAND_DAY:
                            hand = gq.public_date.apply(lambda d: d.replace(day=HAND_DAY[co]))
                            out["n_public_hand"] = int((hand <= asof).sum())
                        else:
                            out["n_public_hand"] = len(pub)
                        allpub = g[g.public_date <= asof]
                        if len(allpub) >= k_recent + step:
                            now = allpub.value.iloc[-k_recent:].sum()
                            then = allpub.value.iloc[-k_recent - step:-step].sum()
                            out["recent_growth"] = (now / then - 1) * 100 if then > 0 else np.nan
                        else:
                            out["recent_growth"] = np.nan
                known = sorted(q for q, (_, d) in ratio.items() if q < qe and d <= asof)
                if known:
                    rp = ratio[known[-1]][0]
                    r4 = float(np.mean([ratio[q][0] for q in known[-4:]]))
                    out.update(ratio_prev=rp, ratio_avg4=r4, ratio_prev_quarter=known[-1], est_main=est.get("main", np.nan))
                    out["solo"] = (est["main"] * rp / ya - 1) * 100 if pd.notna(est.get("main")) and pd.notna(ya) else np.nan
                    out["a_avg4"] = np.log(r4 / rp)
                    out["gap4"] = np.log(r4 / rp)
                    out["lag1"] = np.log(rp / ratio[known[-2]][0]) if len(known) >= 2 else np.nan
                    pq = known[-1]
                    for k in ("dest", "top"):
                        if k in ser and pd.notna(est.get(k)) and pd.notna(est.get("main")) and est["main"] > 0:
                            prev_k = ser[k][ser[k].quarter_end == pq].value.sum()
                            out["d_" + k] = est[k] / est["main"] - prev_k / full[pq][0]
                    if co in PRICE_AS_SIGNAL and "price" in ser and pd.notna(est.get("price")) and pq in full:
                        prev_price = ser["price"][ser["price"].quarter_end == pq].value.sum()
                        # the same no-fit formula with the price-side series in place of the main one
                        out["a_price"] = np.log((est["price"] / prev_price) / (est["main"] / full[pq][0])) if prev_price > 0 and est["main"] > 0 else np.nan
                    if co == "mowi" and pd.notna(est.get("price")):
                        g = ser["price"]
                        prev_year = g[(g.quarter_end == qe - pd.DateOffset(years=1) + pd.offsets.QuarterEnd(0))].value.mean()
                        out["px"] = np.log(est["price"] / prev_year) if prev_year and prev_year > 0 else np.nan
                    if co == "novo":
                        a, b = usd_q.get(qe), usd_q.get(pq)
                        if h > 3 or a is None:                 # the quarter's average rate is known once the quarter has ended
                            a = usd_q[usd_q.index < qe].iloc[-1] if a is None else a
                        out["px"] = -np.log(a / b) if a and b else np.nan     # a stronger dollar lifts sales reported in kroner
                    if qe in ratio:
                        out["ratio"] = ratio[qe][0]
                        out["y"] = np.log(ratio[qe][0] / rp)
                        out["full_main"] = full[qe][0]
                rows.append(out)
                timing.append({"company": co, "period_end": qe, "h": h, "n_public": out.get("n_public", 0), "n_public_hand": out.get("n_public_hand", 0),
                               "n_total": n_expected, "days_quarter_end_to_release": (rel - qe).days})
    F = pd.DataFrame(rows)
    F.to_csv(HERE / "features.csv", index=False, date_format="%Y-%m-%d")
    # Remy Cointreau: no reported history was collected, so its timing rows use the one release date in the ideas list
    # (quarter to 30 Sep 2026 released 28 Oct 2026, 28 days after quarter end) applied to every quarter. An assumption.
    rem = S[(S.company == "remy") & (S.series == "main") & (S.quarter_end >= "2015-01-01")]
    for qe, g in rem.groupby("quarter_end"):
        for h in HORIZONS:
            asof = qe + pd.Timedelta(days=28 - h)
            timing.append({"company": "remy (release assumed 28 days after quarter end)", "period_end": qe, "h": h, "n_public": int((g.public_date <= asof).sum()),
                           "n_public_hand": int((g.public_date.apply(lambda d: d.replace(day=HAND_DAY["remy"])) <= asof).sum()), "n_total": 3, "days_quarter_end_to_release": 28})
    T = pd.DataFrame(timing)
    T = T[T.period_end >= "2015-01-01"]
    tab = T.groupby(["company", "h"]).agg(readings_in_quarter=("n_total", "first"), public_by_script_avg=("n_public", "mean"), public_by_script_min=("n_public", "min"),
                                           public_by_script_max=("n_public", "max"), public_by_hand_avg=("n_public_hand", "mean"),
                                           days_quarter_end_to_release_median=("days_quarter_end_to_release", "median")).round(2).reset_index()
    tab.to_csv(HERE / "timing.csv", index=False)
    print(tab.to_string(index=False))
    f3 = F[F.h == 3]
    print(f3.groupby("company").agg(quarters=("growth", "count"), with_solo=("solo", "count"), with_y=("y", "count")).to_string())


if __name__ == "__main__":
    main()
