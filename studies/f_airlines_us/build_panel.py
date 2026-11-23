"""Build the panel for the US airlines deep test from the files get_data.py saved.

Writes (all in this folder):
  reported.csv         each company's reported flights by quarter, release date, source link
  release_checks.csv   comparatives printed a year later against the first-published figure
  ontime_monthly.csv   BTS on-time: flights per airline and month, with the month's publication date
  flights_daily.csv    BTS on-time: flights per airline and day (mapped airlines only)
  timing.csv           stage 0: which months of each quarter were public before each release
  sees_company.csv     first check: the count against the reported figure, quarter by quarter
  features.csv         every input of every forecaster, per company, quarter and forecast date

Nothing here scores a forecast, and nothing prints holdout rows (quarters ending 2024-12-31 or
later): console checks are masked to earlier quarters.
"""
import calendar
import csv
import datetime as dt
import glob
import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))                 # python -I leaves the script's folder off the path
import relparse as rp  # noqa: E402

DATA = HERE / "data"
HOLDOUT_START = "2024-12-31"          # last eight quarters: Q4 2024 to Q3 2026
POINTS = {"final": 1, "d3": 3, "d14": 14, "d30": 30, "d60": 60}     # days before the release

# company -> (name, SEC number, reported figure, row pattern, airline codes in the on-time file)
CO = {
    "LUV": ("Southwest Airlines", 92380, "trips flown", r"^trips flown", ["WN"]),
    "AAL": ("American Airlines (mainline)", 6201, "mainline departures (thousands)", r"^departures", ["AA"]),
    "SKYW": ("SkyWest", 793733, "departures", r"^departures", ["OO"]),
    "JBLU": ("JetBlue", 1158463, "departures", r"^departures", ["B6"]),
    "ALK": ("Alaska Air Group", 766421, "departures (thousands, group)", r"^departures", ["AS"]),
    "ULCC": ("Frontier", 1670076, "departures", r"^departures", ["F9"]),
}
SCALE = {"AAL": 1000.0, "ALK": 1000.0}
HAWAIIAN_FROM = "2024-09-18"          # Alaska completed the Hawaiian takeover; HA flights count for ALK from here


def qend(d):
    """Quarter end on or before date d."""
    m = (d.month - 1) // 3 * 3
    if m == 0:
        return dt.date(d.year - 1, 12, 31)
    return dt.date(d.year, m, calendar.monthrange(d.year, m)[1])


def prev_q(e, n=1):
    for _ in range(n):
        e = qend(e - dt.timedelta(days=1)) if (e.month, e.day) in ((3, 31), (6, 30), (9, 30), (12, 31)) else qend(e)
    return e


def months_of(e):
    return [(e.year, e.month - 2), (e.year, e.month - 1), (e.year, e.month)]


# ------------------------------------------------------------------ reported figures
def read_release(tick, path, pattern=None):
    """-> (current quarter, year-ago quarter, row label) or None."""
    rw = rp.rows(pathlib.Path(path).read_text(encoding="utf-8", errors="replace"))
    rx = re.compile(pattern or CO[tick][3], re.I)
    # Southwest's monthly traffic reports (filed until January 2019) print the month first, then the
    # quarter under a heading such as "SECOND QUARTER": read the quarter's block, not the month's.
    start = 0
    for i, r in enumerate(rw):
        if len(r) == 1 and re.match(r"^(first|second|third|fourth) quarter$", r[0].strip(), re.I):
            start = i
            break
    for i, r in enumerate(rw):
        if i < start or not rx.search(r[0]):
            continue
        n = rp.nums(r)
        label = r[0]
        if len(n) < 2:                      # a heading ("Departures (thousands):") with Mainline on the next row
            for j in range(i + 1, min(i + 3, len(rw))):
                if rw[j][0].lower().startswith("mainline") and len(rp.nums(rw[j])) >= 2:
                    n, label = rp.nums(rw[j]), r[0] + " " + rw[j][0]
                    break
        if len(n) >= 2 and n[0] > 20 and n[1] > 20:
            return n[0], n[1], label
    return None


EXTRA = set((HERE / "extra_filings.txt").read_text().split()) if (HERE / "extra_filings.txt").exists() else set()


def reported():
    lst = list(csv.DictReader(open(HERE / "sec_8k_list.csv")))
    out, seen = [], []
    for tick, (name, cik, fig, _, _) in CO.items():
        for f in sorted(glob.glob(str(DATA / "sec" / tick / "*.htm*"))):
            base = pathlib.Path(f).name
            date, acc = base[:10], base[11:31]
            if acc in EXTRA:               # filings read only for the pre-announcement check
                continue
            got = read_release(tick, f)
            d = dt.date.fromisoformat(date)
            e = qend(d)
            lag = (d - e).days
            docname = base[32:]
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{docname}"
            seen.append([tick, date, acc, docname, lag, bool(got), got[2] if got else ""])
            if not got or lag > 75:
                continue
            sc = SCALE.get(tick, 1.0)
            out.append({"company": tick, "period_end": str(e), "reported_value": got[0] * sc,
                        "year_ago_in_release": got[1] * sc, "release_date": date, "days_after_quarter_end": lag,
                        "source_url": url, "note": got[2]})
    rep = pd.DataFrame(out).sort_values(["company", "period_end", "release_date"])
    # the earliest document that gave the figure for a quarter is its first publication
    rep = rep.drop_duplicates(["company", "period_end"], keep="first").reset_index(drop=True)
    rep["backfilled"] = 0
    # Quarters whose own release was not read (before the first release read, or a release that did
    # not parse): take the comparative printed a year later, dated to THAT later release. Such rows
    # are used only as lagged inputs (public from the later date), never as a quarter to forecast.
    have = {(r.company, r.period_end) for r in rep.itertuples()}
    add = []
    for r in rep.itertuples():
        ya = str(prev_q(dt.date.fromisoformat(r.period_end), 4))
        if (r.company, ya) not in have:
            have.add((r.company, ya))
            add.append({"company": r.company, "period_end": ya, "reported_value": r.year_ago_in_release,
                        "year_ago_in_release": np.nan, "release_date": r.release_date, "days_after_quarter_end": "",
                        "source_url": r.source_url, "note": "comparative printed a year later (own release not read)",
                        "backfilled": 1})
    rep = pd.concat([rep, pd.DataFrame(add)], ignore_index=True).sort_values(["company", "period_end"]).reset_index(drop=True)
    rep.to_csv(HERE / "reported.csv", index=False)
    pd.DataFrame(seen, columns=["company", "filing_date", "accession", "document", "days_after_quarter_end",
                                "figure_found", "row_label"]).to_csv(HERE / "releases_read.csv", index=False)
    return rep


OTHER = {"LUV": {"passengers": r"^revenue passengers carried", "seat_miles_thousands": r"^available seat miles",
                 "seats_flown": r"^seats flown"}}


def other_stats(rep):
    """Southwest only, for the first check: passengers, seat miles and seats of each quarter, from the
    same document that gave trips flown. Not forecast; never used as an input."""
    rows = []
    for r in rep[(rep["backfilled"] == 0) & rep["company"].isin(OTHER)].itertuples():
        f = glob.glob(str(DATA / "sec" / r.company / (r.release_date + "_*_" + r.source_url.rsplit("/", 1)[1])))
        if not f:
            continue
        for stat, pat in OTHER[r.company].items():
            got = read_release(r.company, f[0], pat)
            if got:
                rows.append([r.company, r.period_end, stat, got[0], got[1], r.source_url])
    o = pd.DataFrame(rows, columns=["company", "period_end", "stat", "value", "year_ago_in_release", "source_url"])
    o.to_csv(HERE / "reported_other.csv", index=False)
    return o


def luv_months_2018():
    """Southwest's own MONTHLY trips flown, from its four 2018 traffic reports (the month block that
    precedes the quarter block): the only month-level check of the count there is."""
    rows = []
    for f in sorted(glob.glob(str(DATA / "sec" / "LUV" / "201[89]-*_ex991-*.htm"))):
        rw = rp.rows(pathlib.Path(f).read_text(encoding="utf-8", errors="replace"))
        for r in rw:
            if re.match(r"^trips flown", r[0], re.I) and len(rp.nums(r)) >= 2:
                d = dt.date.fromisoformat(pathlib.Path(f).name[:10])
                e = qend(d)
                rows.append([f"{e.year}-{e.month:02d}", rp.nums(r)[0], rp.nums(r)[1], pathlib.Path(f).name])
                break
    return pd.DataFrame(rows, columns=["ym", "trips_flown_month", "year_ago", "document"])


def release_checks(rep):
    """The year-ago figure printed in each release against the figure first published a year earlier."""
    first = {(r.company, r.period_end): r.reported_value for r in rep.itertuples() if not r.backfilled}
    rows = []
    for r in rep[rep["backfilled"] == 0].itertuples():
        ya = str(prev_q(dt.date.fromisoformat(r.period_end), 4))
        if (r.company, ya) in first:
            a, b = first[(r.company, ya)], r.year_ago_in_release
            rows.append([r.company, r.period_end, ya, a, b, round(100 * (b / a - 1), 2)])
    ch = pd.DataFrame(rows, columns=["company", "release_for", "year_ago_quarter", "first_published",
                                     "as_printed_a_year_later", "restated_pct"])
    ch.to_csv(HERE / "release_checks.csv", index=False)
    return ch


# ------------------------------------------------------------------ on-time counts
def ontime():
    files = sorted(glob.glob(str(DATA / "bts" / "daily" / "ontime_*.csv")))
    d = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    d = d.rename(columns={"Reporting_Airline": "airline", "FlightDate": "date"})
    d["date"] = d["date"].astype(str).str[:10]
    d["ym"] = d["date"].str[:7]
    st = pd.read_csv(HERE / "ontime_release_dates.csv")
    st["ym"] = st["year"].astype(str) + "-" + st["month"].astype(str).str.zfill(2)
    ok = st[st["stamp_usable"] == 1]
    med = int(ok[ok["year"] <= 2021]["days_after_month_end"].median())
    pub = {}
    for r in st.itertuples():
        end = dt.date(r.year, r.month, calendar.monthrange(r.year, r.month)[1])
        if r.stamp_usable == 1:
            pub[r.ym] = (dt.date.fromisoformat(r.listing_stamp), 0)
        else:
            pub[r.ym] = (end + dt.timedelta(days=med), 1)       # assumed: the median lag of 2019 to 2021
    m = d.groupby(["airline", "ym"]).agg(scheduled=("scheduled", "sum"), cancelled=("cancelled", "sum"),
                                         flown=("flown", "sum"), miles_flown=("miles_flown", "sum"),
                                         hawaii_flown=("hawaii_flown", "sum"), days=("date", "nunique"),
                                         file_internal_date=("file_internal_date", "first")).reset_index()
    m["published"] = m["ym"].map(lambda k: str(pub[k][0]))
    m["published_assumed"] = m["ym"].map(lambda k: pub[k][1])
    m.to_csv(HERE / "ontime_monthly.csv", index=False)
    return d, m, pub, med


def company_daily(d):
    """Flown flights per company and day (the airline codes mapped to it)."""
    frames = []
    for tick, (_, _, _, _, codes) in CO.items():
        x = d[d["airline"].isin(codes)].groupby("date")["flown"].sum()
        if tick == "ALK":
            ha = d[(d["airline"] == "HA") & (d["date"] >= HAWAIIAN_FROM)].groupby("date")["flown"].sum()
            x = x.add(ha, fill_value=0)
        frames.append(pd.DataFrame({"company": tick, "date": x.index, "flown": x.values}))
    cd = pd.concat(frames, ignore_index=True)
    cd.to_csv(HERE / "flights_daily.csv", index=False)
    return cd


# ------------------------------------------------------------------ features
def build(rep, cd, pub, last_ym):
    cd = cd.copy()
    cd["d"] = pd.to_datetime(cd["date"])
    rows, timing = [], []
    for tick in CO:
        r = rep[rep["company"] == tick].set_index("period_end")
        day = cd[cd["company"] == tick].set_index("d")["flown"].sort_index()
        if day.empty:
            continue
        mon = day.groupby(day.index.strftime("%Y-%m")).sum()
        first_ym = mon.index.min()

        def msum(keys):
            ks = ["%04d-%02d" % k for k in keys]
            if any(k not in mon.index or k > last_ym for k in ks):
                return np.nan
            return float(mon[ks].sum())

        def qcount(e):
            return msum(months_of(e))

        def dsum(start, n):
            """Flown flights on the n days from start (nan if any day is outside the data)."""
            if n <= 0:
                return np.nan
            idx = pd.date_range(start, periods=n)
            if idx[-1] > day.index.max() or idx[0] < day.index.min():
                return np.nan
            return float(day.reindex(idx).fillna(0).sum())

        for pe in r.index:
            e = dt.date.fromisoformat(pe)
            if pe < "2019-03-31" or r.loc[pe, "backfilled"] == 1:
                continue
            rel = dt.date.fromisoformat(r.loc[pe, "release_date"])
            ya = prev_q(e, 4)
            lag = {n: (str(prev_q(e, n)) if str(prev_q(e, n)) in r.index else None) for n in (1, 4, 5, 8, 2, 3)}

            def val(n):
                """Reported figure n quarters back, as first published."""
                k = str(prev_q(e, n))
                return float(r.loc[k, "reported_value"]) if k in r.index else np.nan

            def reldate(n):
                k = str(prev_q(e, n))
                return dt.date.fromisoformat(r.loc[k, "release_date"]) if k in r.index else None

            row = {"company": tick, "period_end": pe, "release_date": str(rel), "actual": float(r.loc[pe, "reported_value"]),
                   "rep_l1": val(1), "rep_l2": val(2), "rep_l3": val(3), "rep_l4": val(4), "rep_l5": val(5), "rep_l8": val(8),
                   "rep_l1_release": str(reldate(1)) if reldate(1) else "",
                   "ya_in_release": float(r.loc[pe, "year_ago_in_release"])}
            ms, ms_ya = months_of(e), months_of(ya)
            row["cnt_full"], row["cnt_full_ya"] = qcount(e), qcount(ya)
            # collector versions (a daily count public the next day): parts of the quarter
            qs, qs_ya = dt.date(ms[0][0], ms[0][1], 1), dt.date(ms_ya[0][0], ms_ya[0][1], 1)
            for nm, keys, keys_ya in (("m1", ms[:1], ms_ya[:1]), ("m12", ms[:2], ms_ya[:2])):
                row["cnt_" + nm], row["cnt_" + nm + "_ya"] = msum(keys), msum(keys_ya)
            for nd in (10, 20):
                row[f"cnt_day{nd}"], row[f"cnt_day{nd}_ya"] = dsum(qs, nd), dsum(qs_ya, nd)
            # ratios reported/counted of earlier quarters, with the date both sides were public
            hist = []
            for n in range(1, 9):
                q = prev_q(e, n)
                k = str(q)
                if k in r.index:
                    c, c4 = qcount(q), qcount(prev_q(q, 4))
                    k4 = str(prev_q(q, 4))
                    known = max(dt.date.fromisoformat(r.loc[k, "release_date"]), pub.get("%04d-%02d" % months_of(q)[2], (dt.date.min, 0))[0])
                    hist.append({"n": n, "R": float(r.loc[k, "reported_value"]) / c if c and not np.isnan(c) else np.nan,
                                 "trend": (float(r.loc[k, "reported_value"]) / float(r.loc[k4, "reported_value"])) / (c / c4)
                                 if k4 in r.index and c4 and not np.isnan(c) and not np.isnan(c4) else np.nan,
                                 "known": known})
            for pt, back in POINTS.items():
                D = rel - dt.timedelta(days=back)
                pubm = [k for k in ms if pub["%04d-%02d" % k][0] <= D]
                kk = len(pubm)
                row[f"k_{pt}"] = kk
                if kk:
                    a, b = msum(pubm), msum([(y - 1, m) for y, m in pubm])
                    row[f"g_part_{pt}"] = a / b if b else np.nan
                else:
                    row[f"g_part_{pt}"] = np.nan
                # latest three public months at D (whatever quarter they fall in)
                allm = sorted(k for k in pub if pub[k][0] <= D and k >= first_ym and k <= last_ym)
                l3 = [(int(k[:4]), int(k[5:])) for k in allm[-3:]]
                a, b = msum(l3), msum([(y - 1, m) for y, m in l3])
                row[f"g_l3_{pt}"] = a / b if len(l3) == 3 and b else np.nan
                row[f"l3_last_month_{pt}"] = allm[-1] if allm else ""
                # the date the signal used by the script forecast became public
                used = pubm if kk else l3
                row[f"signal_date_{pt}"] = str(max(pub["%04d-%02d" % k][0] for k in used)) if used else ""
                h = [x for x in hist if x["known"] <= D]
                hr = [x for x in h if not np.isnan(x["R"])]
                ht = [x for x in h if not np.isnan(x["trend"])]
                row[f"R_last_{pt}"] = hr[0]["R"] if hr else np.nan
                row[f"R_avg4_{pt}"] = float(np.mean([x["R"] for x in hr[:4]])) if len(hr) >= 4 else np.nan
                row[f"R_ya_{pt}"] = next((x["R"] for x in hr if x["n"] == 4), np.nan)
                row[f"trend2_{pt}"] = float(np.mean([x["trend"] for x in ht[:2]])) if len(ht) >= 2 else np.nan
                # collector: quarter to date, days up to D-1, against the same days from the year-ago quarter start
                nd = min((D - qs).days, (e - qs).days + 1)
                a, b = dsum(qs, nd), dsum(qs_ya, nd)
                row[f"g_qtd_{pt}"] = a / b if nd >= 7 and b else np.nan
                row[f"qtd_days_{pt}"] = max(nd, 0)
            rows.append(row)
            f = pubm_final = [k for k in ms if pub["%04d-%02d" % k][0] <= rel - dt.timedelta(days=1)]
            timing.append({"company": tick, "period_end": pe, "release_date": str(rel),
                           "release_days_after_quarter_end": (rel - e).days,
                           **{f"month{i+1}_published": str(pub["%04d-%02d" % k][0]) for i, k in enumerate(ms)},
                           **{f"month{i+1}_assumed": pub["%04d-%02d" % k][1] for i, k in enumerate(ms)},
                           "months_public_before_release": len(f),
                           "days_from_newest_public_month_to_release":
                               (rel - max(pub["%04d-%02d" % k][0] for k in f)).days if f else "",
                           "lead_days_with_daily_collector": (rel - e).days - 1})
    return pd.DataFrame(rows), pd.DataFrame(timing)


def sees(feat, rep):
    f = feat.copy()
    f["ratio"] = f["actual"] / f["cnt_full"]
    f["g_rep"] = 100 * (f["actual"] / f["rep_l4"] - 1)
    f["g_cnt"] = 100 * (f["cnt_full"] / f["cnt_full_ya"] - 1)
    f["ratio_yoy_pct"] = f["g_rep"] - f["g_cnt"]
    oth = pd.read_csv(HERE / "reported_other.csv", dtype={"period_end": str})
    for stat in ("passengers", "seat_miles_thousands", "seats_flown"):
        x = oth[oth["stat"] == stat].set_index(["company", "period_end"])
        key = list(zip(f["company"], f["period_end"]))
        f[stat] = [x["value"].get(k, np.nan) for k in key]
        f["g_" + stat] = [100 * (x["value"].get(k, np.nan) / x["year_ago_in_release"].get(k, np.nan) - 1)
                          if k in x.index else np.nan for k in key]
    f["passengers_per_counted_flight"] = f["passengers"] / f["cnt_full"]
    f[["company", "period_end", "actual", "cnt_full", "ratio", "g_rep", "g_cnt", "ratio_yoy_pct", "passengers",
       "passengers_per_counted_flight", "g_passengers", "g_seat_miles_thousands", "g_seats_flown"]].to_csv(
        HERE / "sees_company.csv", index=False)
    return f


if __name__ == "__main__":
    rep = reported()
    ch = release_checks(rep)
    other_stats(rep)
    d, m, pub, med = ontime()
    last_ym = d["ym"].max()
    cd = company_daily(d)
    feat, timing = build(rep, cd, pub, last_ym)
    feat.to_csv(HERE / "features.csv", index=False)
    timing.to_csv(HERE / "timing.csv", index=False)
    s = sees(feat, rep)
    print("reported quarters per company:", rep.groupby("company").size().to_dict())
    print("on-time months read:", d["ym"].nunique(), "from", d["ym"].min(), "to", last_ym, "| assumed lag for unusable stamps:", med)
    print("restated comparatives over 0.5%:")
    print(ch[(ch["restated_pct"].abs() > 0.5) & (ch["release_for"] < HOLDOUT_START)].to_string(index=False))
    print("  (releases for holdout quarters are checked in the file but not printed)")
    lm = luv_months_2018().merge(m[m["airline"] == "WN"][["ym", "flown", "scheduled"]], on="ym", how="left")
    lm["count_over_reported_pct"] = (100 * (lm["flown"] / lm["trips_flown_month"] - 1)).round(2)
    lm.to_csv(HERE / "luv_monthly_check_2018.csv", index=False)
    print("\nSouthwest's own monthly trips flown (2018 traffic reports) against the on-time count:")
    print(lm.to_string(index=False))
    pre = s[s["period_end"] < HOLDOUT_START]
    print("\nratio reported/counted before the holdout (holdout rows are not printed):")
    print(pre.pivot(index="period_end", columns="company", values="ratio").round(3).to_string())
