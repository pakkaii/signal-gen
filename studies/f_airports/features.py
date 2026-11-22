"""Features for the airports deep test: one row per operator, month and number of days before the release.

Run:  .venv/Scripts/python -I studies/f_airports/features.py

Timing assumption (see deep_results.md, Stage 0). Eurocontrol's file gives daily counts but is published once a month,
about 16 days after month end, usually after the operator has reported. A daily tracker archive (adsb.lol) publishes each
day's flights the next day. The backtest therefore uses Eurocontrol's daily counts as a stand-in for what a daily tracker
count would have shown: a day's flights count as public the day after. Passengers of an earlier month count as public
from that month's release date.

Forecasts of year-on-year passenger growth (%), nothing fitted:
  f_solo      flights so far scaled to a month x passengers per flight in the last reported month
  f_seasonal  flight growth x the recent year-on-year trend in passengers per flight (average of the last three reported months)
  f_avg12     flights x the twelve-month average passengers per flight
  f_flights   flight growth alone
  f_script    what a script can do today with Eurocontrol's monthly file: the seasonal formula with the flight growth of
              the last reported month in place of the month being forecast (that month's file is not out yet)
Also writes timing.csv.
"""
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
HORIZONS = [30, 21, 14, 7, 3, 1]
TRACKER_LAG = 1          # days until a day's flights are public in a daily tracker archive
NAMES = {"aena": "Aena (Spanish network)", "athens": "Athens International Airport", "fraport": "Fraport (Frankfurt)",
         "vienna": "Flughafen Wien (Vienna)", "zurich": "Flughafen Zuerich", "copenhagen": "Copenhagen Airports", "adp": "Aeroports de Paris (CDG + Orly)"}


def prev(m, k=1):
    return (pd.Period(m, "M") - k).strftime("%Y-%m")


def main():
    P = pd.read_csv(HERE / "panel.csv", parse_dates=["period_end", "release_date", "eurocontrol_file_public"], dtype={"month": str})
    D = pd.read_csv(HERE / "flights_daily.csv", parse_dates=["date"])
    rows, timing = [], []
    for o, p in P.groupby("operator"):
        p = p.set_index("month")
        d = D[D.operator == o].set_index("date").flights
        cum = d.groupby(d.index.strftime("%Y-%m")).cumsum()
        pax, fl, rel = p.passengers, p.flights_full_month, p.release_date
        ratio = pax / fl

        def flights_to(m, day):
            """Flights in month m from day 1 to `day` (capped at the month's length)."""
            end = pd.Timestamp(m + "-01") + pd.offsets.MonthEnd(0)
            dd = min(pd.Timestamp(m + "-01") + pd.Timedelta(days=day - 1), end)
            return cum.get(dd, np.nan)

        for m in p.index:
            m12 = prev(m, 12)
            if m12 not in p.index or pd.isna(fl.get(m)) or pd.isna(fl.get(m12)) or pd.isna(pax.get(m12)):
                continue
            end, start = p.period_end[m], pd.Timestamp(m + "-01")
            growth = p.own_growth_pct[m] if pd.notna(p.own_growth_pct[m]) else (pax[m] / pax[m12] - 1) * 100
            m1, m13 = prev(m), prev(m, 13)
            last_growth = (pax[m1] / pax[m13] - 1) * 100 if m1 in pax.index and m13 in pax.index else np.nan
            for h in HORIZONS:
                asof = rel[m] - pd.Timedelta(days=h)
                cutoff = asof - pd.Timedelta(days=TRACKER_LAG)
                days = int(min(max((cutoff - start).days + 1, 0), end.day))
                if days >= end.day:
                    est = fl[m]
                elif days == 0:
                    est = np.nan
                else:
                    part, part_ly = flights_to(m, days), flights_to(m12, days)
                    est = part * fl[m12] / part_ly if part_ly and part_ly > 0 else np.nan
                known = [k for k in p.index if k < m and rel[k] < asof and pd.notna(ratio.get(k))]
                k = known[-1] if known else None
                r = {"operator": o, "month": m, "period_end": end.date(), "h": h, "asof": asof.date(), "release_date": rel[m].date(),
                     "release_estimated": bool(p.release_estimated[m]), "days_public": days, "share_of_month_public": round(days / end.day, 3),
                     "flights_est": est, "flights_full_month": fl[m], "passengers": pax[m], "pax_per_flight": ratio[m],
                     "growth": growth, "last_growth": last_growth, "last_reported_month": k}
                if k and pd.notna(est):
                    fg = est / fl[m12]
                    tr = [ratio[j] / ratio[prev(j, 12)] for j in (k, prev(k), prev(k, 2)) if j in ratio.index and prev(j, 12) in ratio.index
                          and pd.notna(ratio[j]) and pd.notna(ratio[prev(j, 12)])]
                    win = [prev(k, i) for i in range(12)]
                    r["f_solo"] = (est * ratio[k] / pax[m12] - 1) * 100
                    r["f_flights"] = (fg - 1) * 100
                    if len(tr) == 3:
                        trend = float(np.mean(tr))
                        r["f_seasonal"] = (fg * trend - 1) * 100
                        r["x_flight_growth"] = np.log(fg) * 100
                        r["x_ratio_trend"] = np.log(trend) * 100
                        k12 = prev(k, 12)
                        if k12 in fl.index and pd.notna(fl[k12]):
                            r["f_script"] = (fl[k] / fl[k12] * trend - 1) * 100
                    if all(j in pax.index and pd.notna(fl.get(j)) for j in win):
                        r["f_avg12"] = (est * pax[win].sum() / fl[win].sum() / pax[m12] - 1) * 100
                    k12 = prev(k, 12)
                    if k12 in pax.index:
                        r["x_last_growth"] = np.log(pax[k] / pax[k12]) * 100
                r["y_log_growth"] = np.log(1 + growth / 100) * 100
                rows.append(r)

        # ---- timing row for this operator
        ver = p[~p.release_estimated]
        lag = (ver.release_date - ver.period_end).dt.days
        typ = int((p.release_date - p.period_end).dt.days[p.release_estimated].median())
        ec = pd.read_csv(HERE / "eurocontrol_release_dates.csv", parse_dates=["release_date"])
        ec_lag = (ec.release_date - (ec.release_date - pd.offsets.MonthEnd(1))).dt.days
        t = {"row": NAMES[o], "kind": "operator release of monthly passengers", "script": "see deep_results.md",
             "days_after_month_end": f"{typ} typical; verified {len(lag)} releases, {lag.min()} to {lag.max()}" if len(lag) else f"{typ} (unverified)",
             "eurocontrol_file_first_share": round(float((ec_lag < typ).mean()), 2)}
        for h in (14, 7, 3, 1):
            dd = typ - h - TRACKER_LAG           # days after month end that are already countable
            t[f"month_public_{h}d_before_tracker"] = "all" if dd >= 0 else f"all but the last {-dd} days"
            t[f"month_public_{h}d_before_eurocontrol_file"] = "all" if typ - h > 16 else "none (typical month)"
        timing.append(t)

    F = pd.DataFrame(rows)
    F.to_csv(HERE / "features.csv", index=False)
    print(F.groupby(["operator", "h"]).agg(months=("month", "size"), first=("month", "min"), last=("month", "max"),
                                           share_public=("share_of_month_public", "median"), solo=("f_solo", "count")).to_string())
    src = [
        {"row": "Eurocontrol performance data: airport_traffic_<year>.csv", "kind": "signal (flights per airport per day)",
         "script": "Yes, keyless, on www.eurocontrol.int (ansperformance.eu itself refuses scripts). Terms: copy with credit, not for commercial purposes",
         "days_after_month_end": "published once a month with whole months only: 11 to 21 days after month end, median 16 (22 dated releases)",
         "history": "January 2016 on. 2016-2023 files frozen since March 2024; the files for the last three years are rewritten each month, so recent months can be revised and are not as first published"},
        {"row": "adsb.lol daily archive (GitHub releases, one per day)", "kind": "signal (aircraft tracks; arrivals and departures must be derived)",
         "script": "Yes, keyless, open licence (ODbL). Not downloaded: about 3.5 GB per day",
         "days_after_month_end": "each day is published the next day (20 November 2026 appeared 21 November 05:14 UTC)", "history": "March 2023 on"},
        {"row": "Eurocontrol OPDI flight list (from OpenSky)", "kind": "signal (one row per flight, with airline)",
         "script": "Yes, keyless, monthly files of about 20 MB", "days_after_month_end": "months late (January 2026 file dated 20 May 2026)", "history": "January 2022 on"},
        {"row": "OpenSky Network", "kind": "signal", "script": "No: history needs an account. Not used", "days_after_month_end": "", "history": "2013 on"},
        {"row": "Eurostat avia_paoa", "kind": "reported history only (never a signal)", "script": "Yes, keyless",
         "days_after_month_end": "2 to 7 months (on 22 November 2026: Vienna to September, Spain and Zurich to June, Frankfurt and Copenhagen to May, Athens and Paris to April)", "history": "2015 on downloaded"},
    ]
    pd.DataFrame(src + timing).to_csv(HERE / "timing.csv", index=False)
    print(pd.DataFrame(timing).T.to_string())


if __name__ == "__main__":
    main()
