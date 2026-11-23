"""Builds the flight-count signals.

1. flights_operator_daily.csv   Eurocontrol "Daily Traffic Variation - Aircraft Operators": flights per airline
   group per day, stitched from the live file and three Internet Archive copies. Each file ("vintage") gives,
   per day, the count for that day ("cur"), for the matching weekday a year earlier ("prev") and for the
   matching weekday in 2019 ("y2019"). Old values are restated between vintages, so every growth rate is
   computed inside ONE vintage (current column against previous-year column of the same file).
2. flights_operator_monthly.csv  per group and month: level, year-on-year growth (same vintage), growth against
   the same month of 2019, and the same for the first 10 and first 20 days of the month.
3. flights_airport_monthly.csv   Eurocontrol monthly airport files (studies/f_airports/data, read only): IFR
   flights per airport per month, with first-10-day and first-20-day counts, 2016 to October 2026.
4. vintage_check.csv             how much the same days differ between vintages; daily airport file v monthly file.
"""
import pathlib
import warnings

import numpy as np
import pandas as pd

warnings.simplefilter("ignore")
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
APT = HERE.parent / "f_airports" / "data" / "eurocontrol"
VINTAGES = [("may24", DATA / "wayback/Aircraft_Operators_20240501.xlsx", "2024-05-01"),
            ("jan26", DATA / "wayback/Aircraft_Operators_20260114.xlsx", "2026-01-13"),
            ("sep26", DATA / "wayback/Aircraft_Operators_20260915.xlsx", "2026-09-15"),
            ("live", DATA / "eurocontrol/Aircraft_Operators_live.xlsx", "2026-11-23")]
# growth for a month is taken from the first vintage in this order that holds the whole month
GROWTH_ORDER = ["may24", "jan26", "live"]
AIRPORTS = {"EDDF": "Frankfurt", "EDDM": "Munich", "LSZH": "Zurich", "LOWW": "Vienna", "EBBR": "Brussels",
            "EGSS": "London Stansted", "EIDW": "Dublin", "LIME": "Bergamo", "EBCI": "Charleroi",
            "EGKK": "London Gatwick", "EGGW": "London Luton", "LSGG": "Geneva", "LFSB": "Basel",
            "LHBP": "Budapest", "LROP": "Bucharest Henri Coanda", "EDDL": "Dusseldorf"}


def read_vintage(path):
    d = pd.read_excel(path, sheet_name="Data")
    d["Entity"] = d["Entity"].str.replace("ø", "o").str.strip()
    out = []
    for col_day, col_f, kind in (("Day", "Flights", "cur"), ("Day Previous Year", "Flights Previous Year", "prev"),
                                 ("Day 2019", "Flights 2019 (Reference)", "y2019")):
        x = d[["Entity", col_day, col_f]].dropna()
        x.columns = ["entity", "day", "flights"]
        x["kind"] = kind
        out.append(x.drop_duplicates(["entity", "day"]))
    return pd.concat(out)


def operator_daily():
    parts = []
    for tag, path, _ in VINTAGES:
        x = read_vintage(path)
        x["vintage"] = tag
        parts.append(x)
    d = pd.concat(parts)
    d["day"] = pd.to_datetime(d["day"])
    return d


def month_sum(s, m, upto=None, tol=2):
    """Sum of a daily Series (indexed by day) over calendar month m (a Period). If up to `tol` days are missing
    (file edges), scale up by days in month / days present. upto = only days 1..upto of the month."""
    last = m.days_in_month if upto is None else min(upto, m.days_in_month)
    days = pd.date_range(m.start_time, periods=last)
    v = s.reindex(days)
    n = int(v.notna().sum())
    if n < last - tol or n == 0:
        return np.nan
    return float(v.sum()) * last / n


def operator_monthly(d):
    """Two families of vintages. "old" = the May 2024 and January 2026 copies, which agree with each other on
    every overlapping day (vintage_check.csv), so their columns are joined into one series from 2 October 2022
    (with May to September 2023 missing). "live" = today's file, used for 2026 against its own 2025 column,
    because its 2025 values differ from the January 2026 copy (group definitions were restated)."""
    rows = []
    months = pd.period_range("2023-10", "2026-11", freq="M")
    for ent, de in d.groupby("entity"):
        ser = {(v, k): g.set_index("day")["flights"] for (v, k), g in de.groupby(["vintage", "kind"])}
        empty = pd.Series(dtype=float)
        old = pd.concat([ser.get(k, empty) for k in (("jan26", "cur"), ("may24", "cur"), ("jan26", "prev"), ("may24", "prev"))])
        old = old[~old.index.duplicated(keep="first")]
        old19 = pd.concat([ser.get(k, empty) for k in (("jan26", "y2019"), ("may24", "y2019"))])
        old19 = old19[~old19.index.duplicated(keep="first")]
        fam = {"old": (old, old, old19),
               "live": (ser.get(("live", "cur"), empty), ser.get(("live", "prev"), empty), ser.get(("live", "y2019"), empty))}
        for m in months:
            v = "old" if m.year <= 2025 else "live"
            cur_s, prev_s, y19_s = fam[v]
            for upto, sfx in ((None, "full"), (10, "d10"), (20, "d20")):
                cur = month_sum(cur_s, m, upto)
                if np.isnan(cur):
                    continue
                m19 = pd.Period(year=2019, month=m.month, freq="M")
                rows.append({"entity": ent, "month": str(m), "part": sfx, "vintage": v, "flights": cur,
                             "flights_year_ago": month_sum(prev_s, m - 12, upto),
                             "flights_2019": month_sum(y19_s, m19, upto)})
    out = pd.DataFrame(rows)
    out["yoy"] = (out["flights"] / out["flights_year_ago"] - 1) * 100
    out["v2019"] = (out["flights"] / out["flights_2019"] - 1) * 100
    return out


def airport_monthly():
    fr = []
    for f in sorted(APT.glob("airport_traffic_*.csv")):
        x = pd.read_csv(f, usecols=["FLT_DATE", "APT_ICAO", "FLT_TOT_1"])
        fr.append(x[x["APT_ICAO"].isin(AIRPORTS)])
    d = pd.concat(fr)
    d["day"] = pd.to_datetime(d["FLT_DATE"].str[:10])
    d["month"] = d["day"].dt.to_period("M").astype(str)
    d["dom"] = d["day"].dt.day
    key = ["APT_ICAO", "month"]
    out = d.groupby(key)["FLT_TOT_1"].agg(flights="sum", days="count")
    out["flights_d10"] = d[d.dom <= 10].groupby(key)["FLT_TOT_1"].sum()
    out["flights_d20"] = d[d.dom <= 20].groupby(key)["FLT_TOT_1"].sum()
    out = out.reset_index()
    out["dim"] = pd.PeriodIndex(out["month"], freq="M").days_in_month
    out = out[out["days"] == out["dim"]].drop(columns=["dim"])
    out["airport"] = out["APT_ICAO"].map(AIRPORTS)
    return out.rename(columns={"APT_ICAO": "icao"}), d


def _cmp(rows, label, a, b, grp):
    df = a - b
    gs = (df.groupby(grp).sum() / b.groupby(grp).sum()).abs()
    rows.append({"check": label, "days_x_groups": len(a), "identical_share": round(float((df == 0).mean()), 3),
                 "total_a": int(a.sum()), "total_b": int(b.sum()),
                 "pct_diff_total": round(float(a.sum() / b.sum() - 1) * 100, 3),
                 "worst_group": gs.idxmax(), "worst_group_pct": round(float(gs.max()) * 100, 2)})


def checks(d, apt_daily):
    rows = []
    piv = d.pivot_table(index=["entity", "day"], columns=["vintage", "kind"], values="flights")
    piv.columns = [f"{a}_{b}" for a, b in piv.columns]
    for a, b in (("live_prev", "jan26_cur"), ("jan26_prev", "may24_cur"), ("live_cur", "sep26_cur"),
                 ("live_prev", "sep26_prev"), ("live_y2019", "jan26_y2019"), ("jan26_y2019", "may24_y2019")):
        x = piv[[a, b]].dropna().reset_index()
        if len(x):
            _cmp(rows, f"operator file: {a} v {b}", x[a], x[b], x["entity"])
    # daily airport file (next morning) against the monthly airport file (about day 16), same days
    a = pd.read_excel(DATA / "eurocontrol/Airports_live.xlsx", sheet_name="Data")
    names = {v: k for k, v in AIRPORTS.items()}
    for col_day, col_f, tag in (("Day", "Flights", "2026 days"), ("Day Previous Year", "Flights Previous Year", "2025 days"),
                                ("Day 2019", "Flights 2019 (Reference)", "2019 days")):
        x = a[["Entity", col_day, col_f]].dropna()
        x.columns = ["airport", "day", "f"]
        x["icao"] = x["airport"].map(names)
        x = x.dropna(subset=["icao"])
        m = x.merge(apt_daily[["APT_ICAO", "day", "FLT_TOT_1"]], left_on=["icao", "day"], right_on=["APT_ICAO", "day"])
        if len(m):
            _cmp(rows, f"daily Airports.xlsx v monthly airport csv, {tag}", m["f"], m["FLT_TOT_1"], m["icao"])
    # restatement per group: 2025 days in today's file against the January 2026 copy
    x = piv[["live_prev", "jan26_cur"]].dropna().reset_index()
    g = x.groupby("entity")[["live_prev", "jan26_cur"]].sum()
    g["pct_diff"] = ((g["live_prev"] / g["jan26_cur"] - 1) * 100).round(2)
    g.reset_index().to_csv(HERE / "restatement_by_group.csv", index=False)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    d = operator_daily()
    d.to_csv(HERE / "flights_operator_daily.csv", index=False)
    om = operator_monthly(d)
    om.to_csv(HERE / "flights_operator_monthly.csv", index=False)
    am, apt_daily = airport_monthly()
    am.to_csv(HERE / "flights_airport_monthly.csv", index=False)
    ck = checks(d, apt_daily)
    ck.to_csv(HERE / "vintage_check.csv", index=False)
    print(ck.to_string())
    print("operator months:", om[om.part == "full"].groupby("entity").month.agg(["min", "max", "count"]).head(8))
    live_airports = set(pd.read_excel(DATA / "eurocontrol/Airports_live.xlsx", sheet_name="Data").Entity)
    print("airports of interest missing from the daily Airports.xlsx:", sorted(set(AIRPORTS.values()) - live_airports))
