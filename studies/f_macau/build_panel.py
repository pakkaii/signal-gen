"""Build panel.csv: one row per operator and quarter for the six Macau concession holders.

Figure: quarterly net/operating revenue of the operator's Macau business, as year-on-year
growth (percent), with the year-ago value taken from the same release where the release
gives one (so both are on the same accounting basis).

  sands   Las Vegas Sands releases: "Macao Operations" segment (from Q3 2016), before that
          the Sands China headline and its stated change   [solo test c_sands_china]  US$m
  galaxy  Galaxy Entertainment group net revenue, HKEX announcements, from 2018  [c_galaxy]  HK$m
  melco   City of Dreams Macau + Studio City + Altira + Mocha, Melco 6-Ks  [c_melco]  US$m
  wynn    Wynn Palace + Wynn Macau operating revenues, Wynn Resorts 8-Ks (parse_us.py)  US$m
  mgm     MGM China net revenues, MGM Resorts 8-Ks (parse_us.py)  US$m
  sjm     SJM (net) gaming revenue, HKEX announcements (sjm_cumulative.csv)  HK$m

Also: the market (DICJ monthly gross gaming revenue summed to quarters), release order,
days from quarter end to release, and the scope flags from scope_changes.csv.
"""
import os
import re
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MOP = {"US$m": 1.03 * 7.80, "HK$m": 1.03}       # patacas per unit (DICJ's 1.03 per HK$, HK$ peg midpoint 7.80)
MON = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
       "Sep": 9, "Sept": 9, "Oct": 10, "Nov": 11, "Dec": 12}


def market_monthly():
    rows = []
    for y in range(2010, 2027):
        p = os.path.join(DATA, f"dicj_{y}.xml")
        if not os.path.exists(p):
            continue
        for rec in ET.parse(p).getroot().iter("RECORD"):
            cells = [c.text or "" for c in rec.findall("DATA")]
            if not cells or cells[0].strip() not in MON:
                continue
            v = cells[1].replace(",", "").strip()
            if re.match(r"^-?[\d.]+$", v):
                rows.append((y, MON[cells[0].strip()], float(v)))
    m = pd.DataFrame(rows, columns=["y", "m", "mop"]).drop_duplicates(["y", "m"])
    m["month_end"] = pd.to_datetime(dict(year=m.y, month=m.m, day=1)) + pd.offsets.MonthEnd(0)
    m["public"] = m.month_end + pd.Timedelta(days=1)       # DICJ publishes on the 1st of the next month
    return m.sort_values("month_end").reset_index(drop=True)


def market_by_game():
    """DICJ quarterly gross revenue by game type (MOP million): VIP baccarat, mass baccarat, slots, total."""
    out = {}
    for y in range(2012, 2027):
        p = os.path.join(DATA, f"dicjq_{y}.xml")
        if not os.path.exists(p):
            continue
        for rep in ET.parse(p).getroot().iter("REPORT"):
            if "game types" not in rep.find("TITLE").text:
                continue
            tot = np.zeros(4)
            for rec in rep.find("DATA").findall("RECORD"):
                c = [(x.text or "").strip() for x in rec.findall("DATA")]
                q = [float(v.replace(",", "")) if re.match(r"^-?[\d.,]+$", v) else np.nan for v in c[-5:-1]]
                tot = tot + np.nan_to_num(q)
                if c[0] in ("VIP Baccarat", "Baccarat", "Slot Machines"):
                    for i in range(4):
                        out.setdefault((y, i + 1), {})[c[0]] = q[i]
            for i in range(4):
                if (y, i + 1) in out:
                    out[(y, i + 1)]["games_total"] = tot[i] if tot[i] > 0 else np.nan
    g = pd.DataFrame.from_dict(out, orient="index")
    g.index = [pd.Timestamp(year=y, month=q * 3, day=1) + pd.offsets.MonthEnd(0) for y, q in g.index]
    g = g.rename(columns={"VIP Baccarat": "vip", "Baccarat": "mass_bac", "Slot Machines": "slots"}).dropna(subset=["vip"])
    return g.sort_index()


def sands():
    w = pd.read_csv(os.path.join(HERE, "solo_sands_reported_wide.csv"), parse_dates=["period_end", "release_date"])
    ops = w.macao_ops.notna()
    return pd.DataFrame({"period_end": w.period_end, "value": np.where(ops, w.macao_ops, w.scl_net),
                         "year_ago": np.where(ops, w.macao_ops_ya, w.scl_net / (1 + w.scl_pct / 100)),
                         "release_date": w.release_date, "source_url": w.url,
                         "note": np.where(ops, "Macao Operations segment", "Sands China headline, year-ago from stated change")})


def galaxy():
    r = pd.read_csv(os.path.join(HERE, "solo_galaxy_reported.csv"), parse_dates=["period_end", "release_date"])
    r = r[r.note.str.startswith("net_revenue")].set_index("period_end")
    ya = r.reported_value.reindex(r.index - pd.offsets.QuarterEnd(4)).values
    return pd.DataFrame({"period_end": r.index, "value": r.reported_value.values, "year_ago": ya,
                         "release_date": r.release_date.values, "source_url": r.source_url.values,
                         "note": "group net revenue; year-ago from the same series (net basis since 2018)"})


def melco():
    ya = pd.read_csv(os.path.join(HERE, "solo_melco_reported_yearago.csv"), parse_dates=["period_end", "release_date"])
    props = ["cod_macau", "studio_city", "altira", "mocha"]
    cur = ya.pivot(index="period_end", columns="series", values="current")
    prev = ya.pivot(index="period_end", columns="series", values="year_ago")
    cur.loc[cur.index < "2015-10-01", "studio_city"] = cur.loc[cur.index < "2015-10-01", "studio_city"].fillna(0)
    prev.loc[cur.index < "2016-10-01", "studio_city"] = prev.loc[cur.index < "2016-10-01", "studio_city"].fillna(0)
    src = pd.read_csv(os.path.join(HERE, "solo_melco_reported.csv"), parse_dates=["period_end"]).groupby("period_end").source_url.first()
    return pd.DataFrame({"period_end": cur.index, "value": cur[props].sum(axis=1, min_count=4).values,
                         "year_ago": prev[props].sum(axis=1, min_count=4).values,
                         "release_date": ya.groupby("period_end").release_date.first().reindex(cur.index).values,
                         "source_url": src.reindex(cur.index).values,
                         "note": "City of Dreams Macau + Studio City + Altira + Mocha"})


def us(name):
    r = pd.read_csv(os.path.join(HERE, name + "_reported.csv"), parse_dates=["period_end", "release_date"])
    if name == "wynn":
        # preliminary results gave Macau net revenue as a narrow range before the full release
        for pe, d in (("2015-12-31", "2016-01-15"), ("2016-03-31", "2016-04-05")):
            r.loc[r.period_end == pe, "note"] = r.loc[r.period_end == pe, "note"] + f"; first public as a preliminary range on {d}"
            r.loc[r.period_end == pe, "release_date"] = pd.Timestamp(d)
    return r[["period_end", "value", "year_ago", "release_date", "source_url", "note"]]


def sjm():
    c = pd.read_csv(os.path.join(HERE, "sjm_cumulative.csv"), parse_dates=["release_date"])
    rows = []
    for y, g in c.groupby("year"):
        p = g.set_index("period")

        def row(q, cur, ya, src, note):
            rows.append({"period_end": pd.Timestamp(year=y, month=q * 3, day=1) + pd.offsets.MonthEnd(0), "value": cur, "year_ago": ya,
                         "release_date": p.release_date[src], "source_url": p.source_url[src], "note": note})
        if "Q1" in p.index:
            row(1, p.current_hkd_m["Q1"], p.year_ago_hkd_m["Q1"], "Q1", "gaming revenue, Q1 announcement")
        if "H1" in p.index and "Q1" in p.index:
            row(2, p.current_hkd_m["H1"] - p.current_hkd_m["Q1"], p.year_ago_hkd_m["H1"] - p.year_ago_hkd_m["Q1"], "H1", "half-year minus Q1")
        if "Q3" in p.index:
            row(3, p.current_hkd_m["Q3"], p.year_ago_hkd_m["Q3"], "Q3", "gaming revenue, Q3 announcement")
        if "FY" in p.index and "9M" in p.index:
            row(4, p.current_hkd_m["FY"] - p.current_hkd_m["9M"], p.year_ago_hkd_m["FY"] - p.year_ago_hkd_m["9M"], "FY", "full year minus nine months")
    return pd.DataFrame(rows)


def main():
    mm = market_monthly()
    mm["period_end"] = mm.month_end + pd.offsets.QuarterEnd(0)
    q = mm.groupby("period_end").agg(mkt_mop=("mop", "sum"), n=("mop", "count"), mkt_public=("public", "max"))
    q = q[q.n == 3].drop(columns="n")
    mm.to_csv(os.path.join(HERE, "market_monthly.csv"), index=False)
    market_by_game().to_csv(os.path.join(HERE, "market_by_game.csv"), index_label="period_end")

    parts = []
    for name, fn, cur in (("sands", sands, "US$m"), ("galaxy", galaxy, "HK$m"), ("melco", melco, "US$m"),
                          ("wynn", lambda: us("wynn"), "US$m"), ("mgm", lambda: us("mgm"), "US$m"), ("sjm", sjm, "HK$m")):
        d = fn().copy()
        d["company"], d["currency"] = name, cur
        d["period_end"] = pd.to_datetime(d.period_end)
        parts.append(d)
    p = pd.concat(parts, ignore_index=True).dropna(subset=["value"])
    p["release_date"] = pd.to_datetime(p.release_date)
    p["growth"] = np.where(p.year_ago > 0, (p.value / p.year_ago - 1) * 100, np.nan)
    p["value_mop"] = p.value * p.currency.map(MOP)
    p = p.merge(q, left_on="period_end", right_index=True, how="left")
    p["mkt_growth"] = (p.mkt_mop / p.period_end.map(lambda d: q.mkt_mop.get(d - pd.offsets.QuarterEnd(4), np.nan)) - 1) * 100
    p["ratio"] = p.value_mop / p.mkt_mop                      # revenue as a share of market GGR
    p["days_to_release"] = (p.release_date - p.period_end).dt.days
    p["report_order"] = p.groupby("period_end").release_date.rank(method="min").astype(int)
    p["n_reporting"] = p.groupby("period_end").company.transform("count")

    sc = pd.read_csv(os.path.join(HERE, "scope_changes.csv"), parse_dates=["first_period", "last_period"])
    p["scope"] = ""
    for _, s in sc.iterrows():
        m = (p.period_end >= s.first_period) & (p.period_end <= s.last_period) & ((p.company == s.company) | (s.company == "ALL"))
        p.loc[m, "scope"] = np.where(p.loc[m, "scope"] == "", s.treatment, p.loc[m, "scope"] + "+" + s.treatment)
    p = p.sort_values(["period_end", "release_date", "company"])
    cols = ["company", "period_end", "value", "year_ago", "growth", "currency", "value_mop", "release_date", "days_to_release",
            "report_order", "n_reporting", "mkt_mop", "mkt_growth", "mkt_public", "ratio", "scope", "source_url", "note"]
    p[cols].round(4).to_csv(os.path.join(HERE, "panel.csv"), index=False)

    print("rows", len(p), "from", p.period_end.min().date(), "to", p.period_end.max().date())
    print(p.groupby("company").agg(n=("value", "size"), first=("period_end", "min"), last=("period_end", "max"),
                                   days=("days_to_release", "median"), order=("report_order", "mean"),
                                   ratio=("ratio", "median")).round(3).to_string())
    rec = p[p.period_end >= "2024-12-31"].pivot(index="period_end", columns="company", values="release_date")
    print(rec.apply(lambda c: c.dt.strftime("%m-%d")).to_string())
    six = p[p.n_reporting == 6].groupby("period_end").ratio.sum()
    print("six operators' revenue as a share of market GGR: median %.3f, min %.3f, max %.3f (n=%d)" % (six.median(), six.min(), six.max(), len(six)))


if __name__ == "__main__":
    main()
