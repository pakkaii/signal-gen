"""Galaxy Entertainment: does Macau's monthly gaming revenue (DICJ) forecast Galaxy's quarterly
gross gaming revenue (GGR) and net revenue, year on year?

Reads data/dicj_YYYY.xml and reported.csv. Prints the results tables.

Forecasts of Galaxy's year-on-year growth for quarter q:
  main   "last quarter's share": Galaxy level = market GGR in q x Galaxy's (GGR or net revenue) / market
         ratio in q-1 (already published), turned into growth against Galaxy's own figure a year earlier.
  alt A  "market growth": Galaxy grows exactly as fast as the market (share same as a year ago).
  alt B  "fitted line": expanding-window least squares of Galaxy log growth on market log growth,
         fitted on earlier quarters only (needs 6).
Simple forecast: "same year-on-year growth as last quarter".
"""
import csv, os, re
import numpy as np
import pandas as pd
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MOP_PER_HKD = 1.03   # DICJ's own conversion, stated on each table

# ---- market: monthly GGR in MOP million from each year's own table (first numeric column)
MON = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
       "Sep": 9, "Sept": 9, "Oct": 10, "Nov": 11, "Dec": 12}
rows = []
for y in range(2010, 2027):
    p = os.path.join(DATA, f"dicj_{y}.xml")
    if not os.path.exists(p):
        continue
    root = ET.parse(p).getroot()
    for rec in root.iter("RECORD"):
        cells = [c.text or "" for c in rec.findall("DATA")]
        if not cells or cells[0].strip() not in MON:
            continue
        v = cells[1].replace(",", "").strip()
        if re.match(r"^-?[\d.]+$", v):
            rows.append((y, MON[cells[0].strip()], float(v)))
m = pd.DataFrame(rows, columns=["y", "m", "mop"]).drop_duplicates(["y", "m"])
m["q"] = (m.m - 1) // 3 + 1
qm = m.groupby(["y", "q"]).agg(mop=("mop", "sum"), n=("m", "count")).reset_index()
qm = qm[qm.n == 3]
qm["mkt_hkd"] = qm.mop / MOP_PER_HKD
qm["period_end"] = pd.to_datetime(qm.y.astype(str) + "-" + (qm.q * 3).astype(str) + "-01") + pd.offsets.MonthEnd(0)
qm = qm.set_index("period_end")[["mkt_hkd"]]
print(f"DICJ months loaded: {len(m)} ({m.y.min()}-{m.m[m.y==m.y.min()].min():02d} to {m.y.max()}-{m.m[m.y==m.y.max()].max():02d})")

# ---- reported
rep = pd.read_csv(os.path.join(HERE, "reported.csv"), parse_dates=["period_end", "release_date"])
rep["series"] = rep.note.str.split(",").str[0]
fig = rep.pivot(index="period_end", columns="series", values="reported_value")
rel = rep.groupby("period_end").release_date.first()
df = fig.join(qm, how="left")
df["release"] = rel
df["share_ggr"] = df.ggr / df.mkt_hkd
df["ratio_nr"] = df.net_revenue / df.mkt_hkd


def lag(s, k):
    """value k quarters earlier, matched by date (gaps stay NaN)"""
    idx = s.index - pd.offsets.QuarterEnd(k)
    return pd.Series(s.reindex(idx).values, index=s.index)


def run(series, ratio_col, label):
    d = pd.DataFrame(index=df.index)
    d["y"] = df[series]
    d["mkt"] = df.mkt_hkd
    d["g"] = d.y / lag(d.y, 4) - 1
    d["gm"] = d.mkt / lag(d.mkt, 4) - 1
    d["g_prev"] = lag(d.g, 1)
    d["ratio_prev"] = lag(df[ratio_col], 1)
    d["f_share"] = d.mkt * d.ratio_prev / lag(d.y, 4) - 1
    d["f_mkt"] = d.gm
    # fitted line on log growth, expanding window, earlier quarters only
    fl = []
    for i, t in enumerate(d.index):
        past = d.loc[d.index < t, ["g", "gm"]].dropna()
        if len(past) < 6 or pd.isna(d.gm.iloc[i]):
            fl.append(np.nan); continue
        b, a = np.polyfit(np.log1p(past.gm), np.log1p(past.g), 1)
        fl.append(np.expm1(a + b * np.log1p(d.gm.iloc[i])))
    d["f_fit"] = fl
    d["f_naive"] = d.g_prev
    d = d.dropna(subset=["g", "f_share", "f_naive"])
    out = []
    for name, sub in (("all quarters", d), ("without 2020-2023", d[(d.index.year < 2020) | (d.index.year > 2023)]),
                      ("from Q3 2024 (year-ago base no longer in recovery)", d[d.index >= "2024-09-30"])):
        e_n = (sub.g - sub.f_naive).abs()
        row = {"set": name, "n": len(sub)}
        for f in ("f_share", "f_mkt", "f_fit"):
            s2 = sub.dropna(subset=[f])
            e = (s2.g - s2[f]).abs()
            en = (s2.g - s2.f_naive).abs()
            row[f + "_wins"] = f"{int((e < en).sum())} of {len(s2)}"
            row[f + "_miss"] = round(100 * e.mean(), 1)
            row[f + "_naive_miss"] = round(100 * en.mean(), 1)
            row[f + "_median_miss"] = round(100 * e.median(), 1)
        row["naive_median_miss"] = round(100 * e_n.median(), 1)
        row["corr_growth"] = round(np.corrcoef(sub.gm, sub.g)[0, 1], 3)
        row["corr_logGrowth"] = round(np.corrcoef(np.log1p(sub.gm), np.log1p(sub.g))[0, 1], 3)
        out.append(row)
    print(f"\n=== {label}: year-on-year growth, misses in percentage points ===")
    for r in out:
        print(f"[{r['set']}] tested quarters {r['n']}, correlation market vs Galaxy growth {r['corr_growth']} (log {r['corr_logGrowth']})")
        for f, nm in (("f_share", "last quarter's share"), ("f_mkt", "market growth"), ("f_fit", "fitted line")):
            print(f"   {nm:22s} wins {r[f+'_wins']:9s} avg miss {r[f+'_miss']:7.1f} (simple {r[f+'_naive_miss']:7.1f})  median miss {r[f+'_median_miss']:.1f} (simple {r['naive_median_miss']:.1f})")
    return d


dg = run("ggr", "share_ggr", "Galaxy GGR")
dn = run("net_revenue", "ratio_nr", "Galaxy net revenue")

print("\n=== Quarter by quarter, GGR (growth %, forecasts %) ===")
show = dg[["g", "gm", "f_share", "f_naive"]].mul(100).round(1)
show["share%"] = (df.share_ggr * 100).round(1)
show["NRgrowth"] = (dn.g * 100).round(1)
show["NR_f_share"] = (dn.f_share * 100).round(1)
print(show.to_string())
show.to_csv(os.path.join(HERE, "comparison.csv"))

print("\n=== Galaxy's share of Macau GGR ===")
sh = df.share_ggr.dropna() * 100
print(sh.round(2).to_string())
qoq = sh.diff().dropna()
yoy = (sh - lag(sh, 4)).dropna()
for nm, s in (("all", None), ("ex 2020-2023", True)):
    a, b = qoq, yoy
    if s:
        keep = lambda x: x[(x.index.year < 2020) | (x.index.year > 2023)]
        a, b = keep(a), keep(b)
    print(f"[{nm}] share change vs previous quarter: mean abs {a.abs().mean():.2f} pp, max abs {a.abs().max():.2f} pp, n={len(a)}")
    print(f"[{nm}] share change vs a year earlier:   mean abs {b.abs().mean():.2f} pp, max abs {b.abs().max():.2f} pp, n={len(b)}")
print(f"share range 2019: {sh[sh.index.year==2019].min():.1f}-{sh[sh.index.year==2019].max():.1f}%;"
      f" 2024-2026: {sh[sh.index.year>=2024].min():.1f}-{sh[sh.index.year>=2024].max():.1f}%")

# ---- lead: DICJ publishes on the first day(s) of the month after the quarter.
lead = (df.release - (df.index + pd.offsets.Day(1))).dt.days
print(f"\nDays from quarter end+1 (DICJ quarter complete) to Galaxy's first release: median {lead.median():.0f}, "
      f"min {lead.min():.0f}, max {lead.max():.0f}")
print("Q1/Q3 (KPI announcements):", lead[df.index.quarter.isin([1, 3])].median(),
      " Q2/Q4 (results):", lead[df.index.quarter.isin([2, 4])].median())

