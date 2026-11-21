"""Landstar: do truckload prices and freight shipments forecast truck revenue per load and loads?

Figures (from build_reported.py): year-on-year growth of total truck revenue per load and of
total truck loads, each quarter against the prior-year quarter printed in the same release.
Loads in a 14-week fiscal quarter are scaled to 13 weeks (x 13/14) before taking growth.

Signals, as they stood the day before each "release" (ALFRED vintages):
  revenue per load <- BLS PPI, long-distance truckload general freight trucking (PCU484121484121)
  loads            <- Cass Freight Index, shipments (FRGSHPUSM649NCIS)
Signal growth = average of the quarter's months available then / same months a year earlier - 1.

Release date: the earliest company disclosure that gives the figure away (a mid-quarter
update or preliminary results, from lead.py), else the earnings release.

Forecasts of each quarter's growth:
  simple: same year-on-year growth as last quarter
  signal: growth = a + b * signal growth, fitted by least squares on all earlier quarters
          (at least 8), using signal history as published the day before the release.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
ALF = os.path.join(DATA, "alfred")
PPI, CASS = "PCU484121484121", "FRGSHPUSM649NCIS"
MIN_TRAIN = 8
_cache = {}


def vintage(sid, date):
    """Series as published on the day before `date` (YYYY-MM-DD)."""
    vd = (dt.date.fromisoformat(date) - dt.timedelta(days=1)).isoformat()
    key = (sid, vd)
    if key not in _cache:
        path = os.path.join(ALF, f"{sid}_{vd}.csv")
        if not os.path.exists(path):
            _cache[key] = None
        else:
            d = pd.read_csv(path)
            d = d[pd.to_numeric(d.iloc[:, 1], errors="coerce").notna()]
            _cache[key] = pd.Series(d.iloc[:, 1].astype(float).values, index=pd.to_datetime(d.iloc[:, 0]))
    return _cache[key]


def months(period_end):
    pe = pd.Timestamp(period_end)
    return [pd.Timestamp(pe.year, pe.month - k, 1) for k in (2, 1, 0)]


def signal_growth(s, period_end):
    """(growth, months available) for the quarter, from series s; None if no month available."""
    if s is None:
        return None, 0
    cur = [m for m in months(period_end) if m in s.index]
    prev = [m - pd.DateOffset(years=1) for m in cur]
    if not cur or any(p not in s.index for p in prev):
        return None, len(cur)
    return s[cur].mean() / s[prev].mean() - 1, len(cur)


def load():
    rep = pd.read_csv(os.path.join(DATA, "reported_detail.csv"))
    early = pd.read_csv(os.path.join(DATA, "early_disclosures.csv"))
    give = early[early.kind.isin(["mid-quarter update", "preliminary results"])]
    first = give.groupby("quarter").date.min()
    rep["giveaway_date"] = rep.period_end.map(first)
    rep["eff_date"] = [min(r, g) if isinstance(g, str) else r for r, g in zip(rep.release_date, rep.giveaway_date)]
    for part in ("total", "bco", "brk"):
        rep[f"g_rpl_{part}"] = rep[f"rpl_{part}"] / rep[f"rpl_{part}_prior"] - 1
        rep[f"g_loads_{part}"] = ((rep[f"loads_{part}"] * 13 / rep.weeks)
                                  / (rep[f"loads_{part}_prior"] * 13 / rep.weeks_prior) - 1)
    return rep.sort_values("period_end").reset_index(drop=True)


def run(rep, fig, sid, date_col, model="change"):
    """model 'change': change in figure growth = a + b * change in signal growth, so the forecast is
    last quarter's growth plus the fitted effect of the signal's change (the main test).
    model 'level': figure growth = a + b * signal growth (run first; reported for comparison)."""
    rows = []
    for i in range(2, len(rep)):
        q = rep.iloc[i]
        d = q[date_col]
        s = vintage(sid, d)
        sg, nm = signal_growth(s, q.period_end)
        sg_prev, n_prev = signal_growth(s, rep.iloc[i - 1].period_end)
        simple = rep.iloc[i - 1][fig]
        train = []
        for j in range(1, i):  # earlier quarters, signal as published now
            x, n = signal_growth(s, rep.iloc[j].period_end)
            x0, n0 = signal_growth(s, rep.iloc[j - 1].period_end)
            y, y0 = rep.iloc[j][fig], rep.iloc[j - 1][fig]
            if x is None or n < 3 or pd.isna(y):
                continue
            if model == "level":
                train.append((x, y))
            elif x0 is not None and n0 == 3 and pd.notna(y0):
                train.append((x - x0, y - y0))
        fc = None
        if sg is not None and len(train) >= MIN_TRAIN and pd.notna(simple):
            X = np.array(train)
            b, a = np.polyfit(X[:, 0], X[:, 1], 1)
            if model == "level":
                fc = a + b * sg
            elif sg_prev is not None:
                fc = simple + a + b * (sg - sg_prev)
        rows.append({"period_end": q.period_end, "date": d, "months": nm, "actual": q[fig],
                     "simple": simple, "signal_growth": sg, "signal_fc": fc})
    return pd.DataFrame(rows)


def score(df, label, excl=False):
    d = df.dropna(subset=["signal_fc"]).copy()
    d = d[d.period_end >= "2015-01-01"]
    if excl:
        d = d[(d.period_end < "2020-01-01") | (d.period_end > "2023-12-31")]
    es, en = (d.signal_fc - d.actual).abs(), (d.simple - d.actual).abs()
    wins = int((es < en).sum())
    return {"test": label, "periods": len(d), "signal wins": wins, "win %": round(100 * wins / len(d)),
            "signal miss (pts)": round(100 * es.mean(), 1), "simple miss (pts)": round(100 * en.mean(), 1),
            # t of the average gain (simple miss - signal miss); above about 2 is unlikely to be luck
            "t": round((en - es).mean() / ((en - es).std(ddof=1) / np.sqrt(len(d))), 1),
            "first": d.period_end.min()[:7], "last": d.period_end.max()[:7]}


def main():
    rep = load()
    out = []
    detail = []
    cases = [("revenue per load", "g_rpl_total", PPI), ("loads", "g_loads_total", CASS)]
    for name, fig, sid in cases:
        for date_col, tag in [("eff_date", "earliest disclosure"), ("release_date", "earnings release")]:
            df = run(rep, fig, sid, date_col)
            df["figure"], df["dated_by"] = name, tag
            detail.append(df)
            out.append(score(df, f"{name}, dated by {tag}, all years"))
            out.append(score(df, f"{name}, dated by {tag}, without 2020-2023", excl=True))
        df = run(rep, fig, sid, "eff_date", model="level")
        out.append(score(df, f"{name}, LEVEL model, dated by earliest disclosure, all years"))
        out.append(score(df, f"{name}, LEVEL model, dated by earliest disclosure, without 2020-2023", excl=True))
    for name, fig, sid in [("BCO revenue per load", "g_rpl_bco", PPI), ("BCO loads", "g_loads_bco", CASS),
                           ("brokerage revenue per load", "g_rpl_brk", PPI),
                           ("brokerage loads", "g_loads_brk", CASS)]:
        df = run(rep, fig, sid, "eff_date")
        out.append(score(df, f"{name}, dated by earliest disclosure, all years"))
        out.append(score(df, f"{name}, dated by earliest disclosure, without 2020-2023", excl=True))
    res = pd.DataFrame(out)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 20)
    print("=== Forecast test (miss = average absolute error in year-on-year growth, percentage points)")
    print(res.to_string(index=False))

    # correlation: complete signal (as published the day before the earnings release) vs figure
    print("\n=== Correlation of signal growth with figure growth (quarters with all 3 months, 2015 on)")
    for name, fig, sid in cases:
        s = vintage(sid, rep.release_date.iloc[-1])
        xs, ys, xs2, ys2, dx, dy, dx2, dy2 = [], [], [], [], [], [], [], []
        pes = []
        for i, q in rep.iterrows():
            if q.period_end < "2015-01-01":
                continue
            x, n = signal_growth(vintage(sid, q.release_date), q.period_end)
            if x is None or n < 3:
                continue
            xs.append(x)
            ys.append(q[fig])
            pes.append(q.period_end)
            if q.period_end < "2020-01-01" or q.period_end > "2023-12-31":
                xs2.append(x)
                ys2.append(q[fig])
        for i in range(1, len(xs)):
            dx.append(xs[i] - xs[i - 1])
            dy.append(ys[i] - ys[i - 1])
            if pes[i] < "2020-01-01" or pes[i - 1] > "2023-12-31":
                dx2.append(dx[-1])
                dy2.append(dy[-1])
        print(f"{name}: growth vs growth r = {np.corrcoef(xs, ys)[0, 1]:.2f} over {len(xs)} quarters, "
              f"without 2020-2023 r = {np.corrcoef(xs2, ys2)[0, 1]:.2f} ({len(xs2)}); "
              f"change in growth vs change in growth r = {np.corrcoef(dx, dy)[0, 1]:.2f} ({len(dx)}), "
              f"without 2020-2023 r = {np.corrcoef(dx2, dy2)[0, 1]:.2f} ({len(dx2)})")
    _ = s

    # lead
    print("\n=== Lead: months of the quarter in each signal the day before each date")
    lead = []
    for _, q in rep[rep.period_end >= "2015-01-01"].iterrows():
        pe = dt.date.fromisoformat(q.period_end)
        r = {"period_end": q.period_end, "release": q.release_date,
             "days_to_release": (dt.date.fromisoformat(q.release_date) - pe).days,
             "giveaway": q.giveaway_date if isinstance(q.giveaway_date, str) else "",
             "days_to_giveaway": ((dt.date.fromisoformat(q.giveaway_date) - pe).days
                                  if isinstance(q.giveaway_date, str) else "")}
        for sid, tag in [(PPI, "ppi"), (CASS, "cass")]:
            r[f"{tag}_months_at_release"] = signal_growth(vintage(sid, q.release_date), q.period_end)[1]
            if r["giveaway"]:
                r[f"{tag}_months_at_giveaway"] = signal_growth(vintage(sid, q.giveaway_date), q.period_end)[1]
            for k in (15, 22):  # vintage files are for quarter end + 14 and + 21 days
                d = (pe + dt.timedelta(days=k)).isoformat()
                v = vintage(sid, d)
                if v is not None and q.period_end >= "2022-01-01":
                    r[f"{tag}_complete_by_qe+{k - 1}d"] = signal_growth(v, q.period_end)[1] == 3
        lead.append(r)
    lead = pd.DataFrame(lead)
    print(lead.to_string(index=False))
    print("\nmedian days from quarter end to earnings release:", lead.days_to_release.median(),
          "| range", lead.days_to_release.min(), "-", lead.days_to_release.max())
    for tag in ("ppi", "cass"):
        print(f"{tag}: complete (3 months) the day before the earnings release in "
              f"{(lead[f'{tag}_months_at_release'] == 3).sum()} of {len(lead)} quarters")
        for k in (14, 21):
            c = lead.get(f"{tag}_complete_by_qe+{k}d")
            if c is not None:
                c = c.dropna()
                print(f"   complete {k} days after quarter end: {int(c.sum())} of {len(c)} quarters (2022 on)")
    g = lead[lead.giveaway != ""]
    print(f"quarters with an earlier company disclosure that gives the figures: {len(g)}; "
          f"median {g.days_to_giveaway.astype(int).median()} days after quarter end "
          f"(negative = before it ends)")
    pd.concat(detail).to_csv(os.path.join(DATA, "forecasts.csv"), index=False)
    lead.to_csv(os.path.join(DATA, "lead.csv"), index=False)


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    main()
