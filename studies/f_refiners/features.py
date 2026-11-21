"""Inputs for the pooled refiners test, built from data/ (imported by analyse.py).

Every input is first a daily series per company; a quarter's value is the mean of
the days in that quarter that were public by a cut-off date. That lets the same
code build the full-quarter inputs and the inputs "as they stood" 30, 14 and 3
days before a company's release.

Inputs (name: what it is; publication lag used)
  crack     regional crack spread (fuel price minus crude, $/bbl), weighted by the company's
            refining capacity in each EIA region (PADD) on 1 January of that year; 3 days
            PADD 1 East Coast: NY Harbor gasoline and diesel minus Brent (50/50)
            PADD 2 Midwest and PADD 4 Rockies: Gulf Coast gasoline and diesel minus WTI (50/50)
            PADD 3 Gulf Coast: Gulf Coast gasoline and diesel minus Brent (50/50)
            PADD 5 West Coast: Los Angeles gasoline (2/3) and diesel (1/3) minus Brent
  cracklag  the same, shifted one month earlier (crude is bought weeks before fuel is sold); 3 days
  bw        Brent minus WTI crude (the inland crude discount); 3 days
  util      EIA weekly refinery utilisation (%) by PADD, capacity-weighted the same way; 5 days
  heat      NASA FIRMS VIIRS (Suomi NPP) heat detections within 2 km of the company's refineries:
            fire radiative power, megawatts, summed per day; log(1 + daily mean); 1 day
            (the keyless archive ends 31 Dec of last year)
  port      IMF PortWatch estimated tanker import tonnes per day at the nearest port to each
            coastal refinery of the company; log(1 + daily mean); 10 days; from 2019
  calls     the same ports, tanker calls per day (used only for the "does it see the plant" check)
"""
import json
import math
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
LAG = {"crack": 3, "cracklag": 3, "bw": 3, "util": 5, "heat": 1, "port": 10, "calls": 10}
LOGGED = {"heat", "port", "calls"}
HEAT_KM = 2.0
PADD_REGION = {1: "east", 2: "midcon", 3: "gulf", 4: "midcon", 5: "west"}


def eia(sid, freq="d"):
    d = pd.read_excel(DATA / "eia" / f"{sid}{freq}.xls", sheet_name="Data 1", skiprows=2)
    d.columns = ["date", "v"]
    return d.dropna().set_index("date")["v"]


def regional_daily():
    brent, wti = eia("RBRTE"), eia("RWTC")
    g = {"east": eia("EER_EPMRU_PF4_Y35NY_DPG"), "gulf": eia("EER_EPMRU_PF4_RGC_DPG"),
         "west": eia("EER_EPMRR_PF4_Y05LA_DPG")}
    d = {"east": eia("EER_EPD2DXL0_PF4_Y35NY_DPG"), "gulf": eia("EER_EPD2DXL0_PF4_RGC_DPG"),
         "west": eia("EER_EPD2DC_PF4_Y05LA_DPG")}
    g["midcon"], d["midcon"] = g["gulf"], d["gulf"]
    crude = {"east": brent, "midcon": wti, "gulf": brent, "west": brent}
    gshare = {"east": 0.5, "midcon": 0.5, "gulf": 0.5, "west": 2 / 3}
    crack = pd.DataFrame({r: gshare[r] * (42 * g[r] - crude[r]) + (1 - gshare[r]) * (42 * d[r] - crude[r])
                          for r in gshare})
    crack_by_padd = pd.DataFrame({p: crack[r] for p, r in PADD_REGION.items()}).dropna()
    util = pd.DataFrame({p: eia(f"W_NA_YUP_R{p}0_PER", "w") for p in PADD_REGION}).dropna()
    return crack_by_padd, util, (brent - wti).dropna()


def km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    h = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(h))


def firms_near(refs):
    """Detections within HEAT_KM of each refinery; cached in data/firms_near_refineries.csv."""
    cache = DATA / "firms_near_refineries.csv"
    if cache.exists():
        return pd.read_csv(cache)
    sites = refs.drop_duplicates(["lat", "lon"])[["lat", "lon"]].values
    out = []
    for f in sorted((DATA / "firms").glob("viirs-snpp_*_United_States.csv")):
        x = pd.read_csv(f, usecols=["latitude", "longitude", "acq_date", "frp", "daynight", "type"])
        la, lo = x["latitude"].values, x["longitude"].values
        for lat, lon in sites:
            box = (np.abs(la - lat) < 0.03) & (np.abs(lo - lon) < 0.04)
            if not box.any():
                continue
            c = x[box].copy()
            c = c[km(c["latitude"].values, c["longitude"].values, lat, lon) <= HEAT_KM]
            c["site_lat"], c["site_lon"] = lat, lon
            out.append(c)
        print("FIRMS filtered", f.name, flush=True)
    out = pd.concat(out)
    out.to_csv(cache, index=False)
    return out


def load():
    """Returns (daily, companies). daily[input][year] is a DataFrame of dates by company,
    built with the refineries and capacity weights of that year (so a quarter and the
    quarter before it are always measured with the same set of plants)."""
    yrs = pd.read_csv(HERE / "refinery_years.csv")
    refs = pd.read_csv(HERE / "refineries.csv")
    yrs = yrs.merge(refs[["company", "site", "state", "lat", "lon"]], on=["company", "site", "state"])
    companies = sorted(yrs["company"].unique())
    crack_p, util_p, bw = regional_daily()
    lag1m = crack_p.copy()
    lag1m.index = lag1m.index + pd.DateOffset(months=1)
    lag1m = lag1m[~lag1m.index.duplicated()]

    # heat: daily FRP per refinery site
    fr = firms_near(refs)
    fr["date"] = pd.to_datetime(fr["acq_date"])
    heat_site = fr.groupby(["site_lat", "site_lon", "date"])["frp"].sum()
    have_site = set(heat_site.index.droplevel(2))
    heat_days = pd.date_range("2012-01-20", fr["date"].max().to_period("Y").end_time.normalize())

    # port: nearest PortWatch port to each refinery (within the 40 km used at download)
    links = pd.read_csv(HERE / "refinery_ports.csv").sort_values("km").drop_duplicates(["company", "refinery"])
    port_of = {(r["company"], r["refinery"]): r["portid"] for _, r in links.iterrows()}
    pw = {}
    for pid in set(port_of.values()):
        d = pd.DataFrame(json.loads((DATA / "portwatch" / f"{pid}.json").read_text()))
        d["date"] = pd.to_datetime(d["date"])
        pw[pid] = d.set_index("date")[["import_tanker", "portcalls_tanker"]]

    daily = {k: {} for k in LAG}
    for y in range(2014, int(yrs["year"].max()) + 1):
        yy = yrs[yrs["year"] == max(y, int(yrs["year"].min()))]
        w = yy.groupby(["company", "PADD"])["capacity_bpcd"].sum().unstack(fill_value=0)
        w = w.div(w.sum(axis=1), axis=0).reindex(columns=list(PADD_REGION), fill_value=0)
        daily["crack"][y] = pd.DataFrame({c: crack_p @ w.loc[c] for c in w.index})
        daily["cracklag"][y] = pd.DataFrame({c: lag1m @ w.loc[c] for c in w.index})
        daily["util"][y] = pd.DataFrame({c: util_p @ w.loc[c] for c in w.index})
        daily["bw"][y] = pd.DataFrame({c: bw for c in w.index})
        h, p, k = {}, {}, {}
        for c, grp in yy.groupby("company"):
            s = pd.Series(0.0, index=heat_days)
            for lat, lon in grp[["lat", "lon"]].drop_duplicates().values:
                if (lat, lon) in have_site:
                    s = s.add(heat_site.loc[(lat, lon)].reindex(heat_days, fill_value=0), fill_value=0)
            h[c] = s
            ports = {port_of[(c, f"{r['site']}, {r['state']}")] for _, r in grp.iterrows()
                     if (c, f"{r['site']}, {r['state']}") in port_of}
            if ports:
                p[c] = sum(pw[x]["import_tanker"] for x in ports)
                k[c] = sum(pw[x]["portcalls_tanker"] for x in ports)
        daily["heat"][y] = pd.DataFrame(h)
        daily["port"][y] = pd.DataFrame(p)
        daily["calls"][y] = pd.DataFrame(k)
    return daily, companies


def qmean(frame, start, end):
    s = frame.loc[start:end]
    return s.mean() if len(s) else pd.Series(np.nan, index=frame.columns)


def build(panel, daily, days_before=None):
    """Level (L) and change (D) of every input for each panel row.

    days_before=None: the whole quarter (what is known by the release; all lags are
    shorter than the gap between quarter end and release).
    days_before=30/14/3: only the days public by that many days before the row's release.
    The previous quarter is always its full mean, so a change is 'quarter so far minus
    last quarter'."""
    L = pd.DataFrame(index=panel.index, columns=list(LAG), dtype=float)
    D = L.copy()
    for i, r in panel.iterrows():
        qe = pd.Timestamp(r["period_end"])
        qs = (qe - pd.offsets.QuarterEnd(1)) + pd.Timedelta(days=1)
        pqe = qe - pd.offsets.QuarterEnd(1)
        pqs = (pqe - pd.offsets.QuarterEnd(1)) + pd.Timedelta(days=1)
        for k, lag in LAG.items():
            fr = daily[k].get(qe.year)
            if fr is None or r["company"] not in fr.columns:
                continue
            s = fr[[r["company"]]]
            end = qe
            if days_before is not None:
                end = min(qe, pd.Timestamp(r["release_date"]) - pd.Timedelta(days=days_before + lag))
            if s.index.max() < min(end, qe) - pd.Timedelta(days=10) or s.index.min() > pqs + pd.Timedelta(days=10):
                continue                          # series does not cover this quarter and the one before
            cur = qmean(s, qs, end).iloc[0]
            prev = qmean(s, pqs, pqe).iloc[0]
            if k in LOGGED:
                cur, prev = math.log1p(cur) if cur == cur else np.nan, math.log1p(prev) if prev == prev else np.nan
            L.loc[i, k], D.loc[i, k] = cur, cur - prev
    return L, D


def public_dates(panel):
    """Date each input for the quarter was complete and public (rule-based from the lags above)."""
    qe = pd.to_datetime(panel["period_end"])
    out = pd.DataFrame(index=panel.index)
    for k, lag in LAG.items():
        out[f"public_{k}"] = (qe + pd.Timedelta(days=lag)).dt.strftime("%Y-%m-%d")
    return out
