"""Builds the two tables the test runs on, from the files in data/ (see get_data.py) and the hand-typed or Quartr-read
company files (polestar_reported.csv, vw_reported_extra.csv, bmw_reported.csv, renault_reported.csv).

Run:  .venv/Scripts/python -I studies/f_car_registrations/build_panel.py

registrations_monthly.csv   one row per source, series and month: the count and the date it became public
    acea   Europe-wide (EU + EFTA + UK) new-car registrations of a maker group, from ACEA's monthly release
    kba    Germany, new passenger-car registrations of the company's brands (and their battery-electric cars)
    fin    Finland, first registrations of the company's brands
panel.csv                   one row per company and quarter: the figure the company reported and its release date
"""
import pathlib

import pandas as pd

import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import parsers as P  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
BRANDS = {"tesla": ["TESLA"], "polestar": ["POLESTAR"], "vw": ["VW", "VOLKSWAGEN", "AUDI", "SKODA", "SEAT", "CUPRA", "PORSCHE"],
          "bmw": ["BMW", "MINI"], "renault": ["RENAULT", "DACIA", "ALPINE"]}
ACEA = {"tesla": "tesla", "vw": "vw_group", "bmw": "bmw_group", "renault": "renault_group"}


def acea_monthly():
    a = P.acea_all()
    rows = []
    for name, g in a.groupby("name"):
        g = g.set_index("ref_month").sort_index()
        month = {m: (r.month, r.pub, False) for m, r in g.iterrows()}
        ytd = {m: r.ytd for m, r in g.iterrows()}
        for m, r in g.iterrows():                                   # last year's figures printed next to this year's
            pm = m - pd.DateOffset(years=1)
            ytd.setdefault(pm, r.ytd_prev)
            month.setdefault(pm, (r.month_prev, pm + pd.offsets.MonthEnd(0) + pd.Timedelta(days=22), True))
        for m in pd.date_range(min(ytd), max(ytd), freq="MS"):       # a month with no release of its own (July, some years)
            p, n = m - pd.DateOffset(months=1), m + pd.DateOffset(months=1)
            if m not in month and n in month and n in ytd and (p in ytd or m.month == 1):
                v = ytd[n] - month[n][0] - (ytd[p] if m.month > 1 else 0)
                month[m] = (v, month[n][1], month[n][2])
        for m, (v, pub, est) in month.items():
            if v > 0:
                rows.append({"source": "acea", "series": name, "month": m, "n": int(v), "pub": pub, "pub_estimated": est})
    return pd.DataFrame(rows)


def national(df, source, lag_days=None):
    rows = []
    for co, brands in BRANDS.items():
        g = df[df.brand.isin(brands)]
        for kind in ("total", "bev"):
            if kind == "bev" and co != "bmw":
                continue
            s = g.groupby("month")[kind].sum()
            for m, v in s.items():
                if source == "kba":
                    pub, est = df[df.month == m].pub.iloc[0], not bool(df[df.month == m].pub_exact.iloc[0])
                    if not 0 <= (pub - (m + pd.offsets.MonthEnd(0))).days <= 40:      # misprinted date in the file
                        pub, est = m + pd.offsets.MonthEnd(0) + pd.Timedelta(days=6), True
                else:
                    pub, est = m + pd.offsets.MonthEnd(0) + pd.Timedelta(days=lag_days), True
                rows.append({"source": source, "series": co if kind == "total" else co + "_bev", "month": m, "n": int(v),
                             "pub": pub, "pub_estimated": est})
    return pd.DataFrame(rows)


def main():
    reg = pd.concat([acea_monthly().assign(series=lambda d: d.series.map({v: k for k, v in ACEA.items()} | {"market": "market"})),
                     national(P.kba_all(), "kba"), national(P.fin_all(), "fin", lag_days=5)], ignore_index=True)
    reg = reg.sort_values(["source", "series", "month"])
    reg.to_csv(HERE / "registrations_monthly.csv", index=False)
    print(reg.groupby(["source", "series"]).agg(first=("month", "min"), last=("month", "max"), months=("n", "size")).to_string())
    lag = (reg[~reg.pub_estimated].assign(lag=lambda d: (d.pub - (d.month + pd.offsets.MonthEnd(0))).dt.days)
           .groupby("source").lag.describe()[["count", "min", "50%", "max"]])
    print("\nDays from month end to publication (recorded dates only):\n", lag.to_string())

    t = P.tesla_reported()
    v, _ = P.vw_reported()
    po = pd.read_csv(HERE / "polestar_reported.csv", parse_dates=["period_end", "release_date"]).rename(columns={"reported_value": "value"})
    po["company"] = "polestar"
    # Volkswagen quarters a script could not read from the press releases: taken from the interim
    # reports through the owner's Quartr connection (see vw_reported_extra.csv; release dates estimated).
    vx = pd.read_csv(HERE / "vw_reported_extra.csv", parse_dates=["period_end", "release_date"]).rename(columns={"reported_value": "value"})
    vx["company"] = "vw"
    vx = vx[~vx.period_end.isin(v.period_end)][["company", "period_end", "value", "release_date", "source_url", "note"]]
    # BMW, Renault and four earlier Polestar quarters: read from the companies' reports through the owner's Quartr
    # connection (make_reported_quartr.py writes the files). BMW is named "bmw_bev" so that it meets the German
    # battery-electric registrations series of the same name; Renault uses only rows on today's scope (without Russia).
    bm = pd.read_csv(HERE / "bmw_reported.csv", parse_dates=["period_end", "release_date"]).rename(columns={"reported_value": "value"})
    bm["company"] = "bmw_bev"
    rn = pd.read_csv(HERE / "renault_reported.csv", parse_dates=["period_end", "release_date"]).rename(columns={"reported_value": "value"})
    rn = rn[rn.scope == "current"].drop(columns="scope")
    rn["company"] = "renault"
    panel = pd.concat([t, v, vx, po, bm, rn], ignore_index=True)
    given = panel.release_estimated.astype(str).str.lower().eq("true") if "release_estimated" in panel else False
    keep_date = given & panel.release_date.notna()             # an estimated date already written in the company's file
    panel["release_estimated"] = panel.release_date.isna() | ((panel.release_date - panel.period_end).dt.days > 60)
    kept = panel.release_date.where(keep_date)
    panel.loc[panel.release_estimated, "release_date"] = panel.period_end + pd.Timedelta(days=12)
    panel["release_estimated"] = panel.release_estimated | given
    panel.loc[keep_date, "release_date"] = kept[keep_date]
    panel = panel[["company", "period_end", "value", "release_date", "release_estimated", "source_url", "note"]].sort_values(["company", "period_end"])
    panel.to_csv(HERE / "panel.csv", index=False)
    print("\n", panel.groupby("company").agg(first=("period_end", "min"), last=("period_end", "max"), quarters=("value", "size"),
                                             estimated_dates=("release_estimated", "sum"),
                                             median_days_to_release=("release_date", lambda s: 0)).drop(columns="median_days_to_release").to_string())
    d = panel[~panel.release_estimated]
    print("Days from quarter end to release:", (d.release_date - d.period_end).dt.days.groupby(d.company).median().to_dict())


if __name__ == "__main__":
    main()
