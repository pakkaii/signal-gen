"""Far East Hospitality Trust: does Singapore's official monthly hotel data forecast the trust's
quarterly hotel RevPAR (year on year)?

Reads data/hotel_stats_monthly.json (STB via data.gov.sg = SingStat M550081) and reported.csv.

Signal: citywide RevPAR = room revenue / available room nights, for the quarter's months,
against the same months a year earlier.
  "before release": only months whose figure was surely out before the trust's release. Rule:
                    a month counts if it ended at least 49 days (7 weeks) before the release date.
                    In practice this is the first two months of the quarter (all three for a few
                    late releases).
  "full quarter":   all three months (hindsight: the third month usually came out after the trust).
Forecasts of the trust's YoY RevPAR change:
  fitted line:   expanding-window least squares of trust YoY on signal YoY, earlier quarters only (min 8)
  market growth: trust YoY = signal YoY
Simple forecast: "same YoY change as last quarter" (previous quarter's actual, even where that value
was only published later, which favours the simple forecast).
"""
import json, os, re
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
LAG_DAYS = 49

d = json.load(open(os.path.join(DATA, "hotel_stats_monthly.json"), encoding="utf-8"))
recs = {r["DataSeries"].strip(): r for r in d["records"]}
months = [k for k in d["records"][0] if re.match(r"^\d{4}[A-Z][a-z]{2}$", k)]


def series(name):
    r = recs[name]
    s = {}
    for k in months:
        v = r.get(k)
        try:
            s[pd.Timestamp(pd.to_datetime(k, format="%Y%b")) + pd.offsets.MonthEnd(0)] = float(v)
        except (TypeError, ValueError):
            pass
    return pd.Series(s).sort_index()


rev = series("Room Revenue") * 1000          # S$
arn = series("Available Room Nights")
mon = pd.DataFrame({"rev": rev, "arn": arn}).dropna()
print(f"hotel statistics: {len(mon)} months, {mon.index.min():%b %Y} to {mon.index.max():%b %Y}")

rep = pd.read_csv(os.path.join(HERE, "reported.csv"), parse_dates=["period_end", "release_date"])
rep["yoy_stated"] = rep.note.str.extract(r"yoy_stated=([-\d.]*)")[0].replace("", np.nan).astype(float) / 100
rep = rep.set_index("period_end")
# first release of each quarter's results (for the 49-day rule); for quarters whose value only
# appeared later in a chart, the trust's half-year / full-year results date is used
first_release = rep.release_date.copy()
for pe, n in rep.note.items():
    m = re.search(r"results \((\d+ \w{3} \d{4})\)", n)
    if m:
        first_release[pe] = pd.to_datetime(m.group(1), format="%d %b %Y")
    elif "1H 2020 results" in n:
        first_release[pe] = pd.Timestamp("2020-07-30")
    elif "1H 2021 results" in n:
        first_release[pe] = pd.Timestamp("2021-07-30")
    elif "1H 2022 results" in n:
        first_release[pe] = pd.Timestamp("2022-07-29")


def lagq(s, k):
    idx = s.index - pd.offsets.QuarterEnd(k)
    return pd.Series(s.reindex(idx).values, index=s.index)


lvl = rep.reported_value.astype(float)
g_lvl = lvl / lagq(lvl, 4) - 1
rep["g"] = rep.yoy_stated.fillna(g_lvl)
rep["g_src"] = np.where(rep.yoy_stated.notna(), "stated", np.where(g_lvl.notna(), "from levels", ""))


def signal(pe, release, mode):
    ms = [pe - pd.offsets.MonthEnd(k) for k in (2, 1, 0)]
    if mode == "before":
        ms = [m for m in ms if m + pd.Timedelta(days=LAG_DAYS) <= release]
    if mode == "lag31":   # if every month came out 31 days after it ended (the one lag observed, Sep 2026)
        ms = [m for m in ms if m + pd.Timedelta(days=31) <= release]
    if not ms:
        return np.nan, 0
    ago = [m - pd.DateOffset(years=1) + pd.offsets.MonthEnd(0) for m in ms]
    try:
        now = mon.loc[ms].sum(); old = mon.loc[ago].sum()
    except KeyError:
        return np.nan, 0
    return (now.rev / now.arn) / (old.rev / old.arn) - 1, len(ms)


for mode in ("before", "lag31", "full"):
    vals = [signal(pe, first_release[pe], mode) for pe in rep.index]
    rep["s_" + mode] = [v[0] for v in vals]
    rep["n_" + mode] = [v[1] for v in vals]

rep["g_prev"] = lagq(rep.g, 1)
print("months used in 'before release' signal:", rep.n_before.value_counts().to_dict())
print("months used if the lag were 31 days:", rep.n_lag31.value_counts().to_dict(),
      "; 3 months only for quarters", [f"{p:%Y-%m}" for p in rep.index[rep.n_lag31 == 3]][:60])

lead = (first_release - rep.index).dt.days
print(f"trust's first release after quarter end: median {lead.median():.0f} days, range {lead.min()}-{lead.max()}")
print(f"third month needs to be out within that time; one observed SingStat update: Sep 2026 data on 30 Oct 2026"
      f" (dataLastUpdated), trust's Q3 2026 update on 29 Oct 2026")


def evaluate(mode):
    s = rep[["g", "s_" + mode, "g_prev"]].dropna().copy()
    s.columns = ["g", "x", "naive"]
    fit = []
    for t in s.index:
        past = s[s.index < t]
        if len(past) < 8:
            fit.append(np.nan); continue
        b, a = np.polyfit(past.x, past.g, 1)
        fit.append(a + b * s.x[t])
    s["fit"] = fit
    s["mkt"] = s.x
    return s


out_tables = {}
for mode, label in (("before", "signal from months out before release (7-week rule)"),
                    ("lag31", "signal if each month were out 31 days after it ended"),
                    ("full", "signal from full quarter (hindsight)")):
    s = evaluate(mode)
    out_tables[mode] = s
    print(f"\n=== {label} ===")
    for name, sub in (("all quarters", s), ("without 2020-2023", s[(s.index.year < 2020) | (s.index.year > 2023)])):
        print(f"[{name}] correlation signal vs trust YoY: {np.corrcoef(sub.x, sub.g)[0,1]:.3f} (n={len(sub)})")
        for f, nm in (("fit", "fitted line"), ("mkt", "market growth")):
            t = sub.dropna(subset=[f])
            e = (t.g - t[f]).abs(); en = (t.g - t.naive).abs()
            print(f"   {nm:14s} wins {int((e < en).sum())} of {len(t)}; avg miss {100*e.mean():.1f} pp vs simple {100*en.mean():.1f} pp;"
                  f" median {100*e.median():.1f} vs {100*en.median():.1f}")

full = rep[["reported_value", "g", "g_src", "s_before", "n_before", "s_full", "g_prev"]].copy()
full["fit_before"] = out_tables["before"].fit
full["fit_full"] = out_tables["full"].fit
for c in ("g", "s_before", "s_full", "g_prev", "fit_before", "fit_full"):
    full[c] = (full[c] * 100).round(1)
full["release"] = first_release.dt.date
full.to_csv(os.path.join(HERE, "comparison.csv"))
print("\n=== quarter by quarter (%), fitted forecasts ===")
print(full.to_string())

