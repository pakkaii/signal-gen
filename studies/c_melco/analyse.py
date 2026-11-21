"""Melco Resorts & Entertainment: does Macau's monthly gaming revenue (DICJ) forecast the
year-on-year growth of Melco's quarterly Macau operating revenue and its group total?

Reads data/dicj_YYYY.xml, reported.csv, reported_yearago.csv and ../c_galaxy/reported.csv.

Figures (US$ million, from each quarter's own earnings release):
  macau  = City of Dreams Macau + Studio City + Altira + Mocha Clubs
  group  = group total operating revenues
Target: year-on-year growth, measured inside one release (current value against the year-ago
value printed in the same release, so both are on the same accounting basis).

Forecasts of growth in quarter q:
  (a) "market growth":        Melco grows as fast as the market's GGR, year on year.
  (b) "last quarter's share": market GGR in q x (Melco figure / market GGR) in q-1, both already
      public, turned into growth against the year-ago figure.
  (c) "fitted line":          expanding-window least squares of Melco log growth on market log
      growth, earlier quarters only (needs 8).
Simple forecast: "same year-on-year growth as last quarter".
"""
import os
import re
import numpy as np
import pandas as pd
import xml.etree.ElementTree as ET
from scipy.stats import binomtest

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MOP_PER_USD = 1.03 * 7.80  # DICJ's MOP/HKD rate times the HKD peg midpoint; cancels out of growth

# ---------------- market (same reader as studies/c_galaxy/analyse.py)
MON = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
       "Sep": 9, "Sept": 9, "Oct": 10, "Nov": 11, "Dec": 12}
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
m["q"] = (m.m - 1) // 3 + 1
qm = m.groupby(["y", "q"]).agg(mop=("mop", "sum"), n=("m", "count")).reset_index()
qm = qm[qm.n == 3]
qm["period_end"] = pd.to_datetime(qm.y.astype(str) + "-" + (qm.q * 3).astype(str) + "-01") + pd.offsets.MonthEnd(0)
mkt = (qm.set_index("period_end").mop / MOP_PER_USD).rename("mkt")
print(f"DICJ months loaded: {len(m)} ({m.y.min()}-01 to {m.y.max()}-{m.m[m.y == m.y.max()].max():02d})")


def lag(s, k):
    idx = s.index - pd.offsets.QuarterEnd(k)
    return pd.Series(s.reindex(idx).values, index=s.index)


# ---------------- reported
ya = pd.read_csv(os.path.join(HERE, "reported_yearago.csv"), parse_dates=["period_end", "release_date"])
PROPS = ["cod_macau", "studio_city", "altira", "mocha"]
cur = ya.pivot(index="period_end", columns="series", values="current")
prev = ya.pivot(index="period_end", columns="series", values="year_ago")
release = ya.groupby("period_end").release_date.first()
# Studio City opened 27 Oct 2015: before that it has no revenue (0, not missing)
for c in PROPS:
    if c not in cur:
        cur[c] = np.nan
        prev[c] = np.nan
sc_open = cur.index < "2015-10-01"
cur.loc[sc_open, "studio_city"] = cur.loc[sc_open, "studio_city"].fillna(0)
prev.loc[cur.index < "2016-10-01", "studio_city"] = prev.loc[cur.index < "2016-10-01", "studio_city"].fillna(0)
# Mocha / Altira after any closure: recorded in reported.csv notes; a missing value stays missing
df = pd.DataFrame(index=cur.index)
df["macau"] = cur[PROPS].sum(axis=1, min_count=len(PROPS))
df["macau_ya"] = prev[PROPS].sum(axis=1, min_count=len(PROPS))
df["group"] = cur["group"]
df["group_ya"] = prev["group"]
df["release"] = release
df = df.join(mkt, how="left")
df["mkt_ya"] = mkt.reindex(df.index - pd.offsets.QuarterEnd(4)).values
print(f"Reported quarters: {len(df)} ({df.index.min().date()} to {df.index.max().date()})")

EX = lambda x: x[(x.index.year < 2020) | (x.index.year > 2023)]


def run(fig, label):
    d = pd.DataFrame(index=df.index)
    d["g"] = df[fig] / df[fig + "_ya"] - 1
    d["gm"] = df.mkt / df.mkt_ya - 1
    d["ratio"] = df[fig] / df.mkt
    d["g_prev"] = lag(d.g, 1)
    d["f_mkt"] = d.gm
    d["f_share"] = df.mkt * lag(d.ratio, 1) / df[fig + "_ya"] - 1
    fl = []
    for t in d.index:
        past = d.loc[d.index < t, ["g", "gm"]].dropna()
        if len(past) < 8 or pd.isna(d.at[t, "gm"]):
            fl.append(np.nan)
            continue
        b, a = np.polyfit(np.log1p(past.gm), np.log1p(past.g), 1)
        fl.append(np.expm1(a + b * np.log1p(d.at[t, "gm"])))
    d["f_fit"] = fl
    d["f_naive"] = d.g_prev
    t = d.dropna(subset=["g", "f_naive", "f_mkt", "f_share"])
    print(f"\n=== {label}: year-on-year growth; misses in percentage points (pp) ===")
    sets = (("all quarters", t), ("without 2020-2023", EX(t)), ("2014-2019 only", t[t.index.year <= 2019]),
            ("without Q1 2020 to Q2 2024 (simple forecast free of pandemic swings)", t[(t.index.year <= 2019) | (t.index >= "2024-09-30")]),
            ("from Q3 2024", t[t.index >= "2024-09-30"]))
    for name, s in sets:
        print(f"[{name}] tested quarters {len(s)}; correlation market growth vs Melco growth "
              f"{np.corrcoef(s.gm, s.g)[0, 1]:.2f} (log growth {np.corrcoef(np.log1p(s.gm), np.log1p(s.g))[0, 1]:.2f})")
        for f, nm in (("f_mkt", "(a) market growth"), ("f_share", "(b) last quarter's share"), ("f_fit", "(c) fitted line")):
            s2 = s.dropna(subset=[f])
            e = (s2.g - s2[f]).abs() * 100
            en = (s2.g - s2.f_naive).abs() * 100
            k = int((e < en).sum())
            p = binomtest(k, len(s2), 0.5, alternative="greater").pvalue
            print(f"   {nm:26s} closer {k:2d} of {len(s2):2d} (sign-test p {p:.3f})  avg miss {e.mean():6.1f} vs simple {en.mean():6.1f}"
                  f"  median {e.median():5.1f} vs {en.median():5.1f}")
    return d


dm = run("macau", "Macau properties (CoD Macau + Studio City + Altira + Mocha)")
dg = run("group", "Group total operating revenues")

out = pd.DataFrame({"market_growth%": dm.gm, "macau_growth%": dm.g, "f_mkt%": dm.f_mkt, "f_share%": dm.f_share,
                    "f_naive%": dm.f_naive, "group_growth%": dg.g, "group_f_share%": dg.f_share}).mul(100).round(1)
out["macau_ratio%"] = (dm.ratio * 100).round(2)
out["macau_usd_m"] = df.macau.round(1)
out["release"] = df.release.dt.date
out.to_csv(os.path.join(HERE, "comparison.csv"))
print("\n=== Quarter by quarter (growth %, forecasts %, Macau revenue / market GGR %) ===")
print(out.to_string())

# ---------------- share moves: Melco against Galaxy
print("\n=== How much the share moves each quarter (outside 2020-2023 unless stated) ===")
gal = pd.read_csv(os.path.join(HERE, "..", "c_galaxy", "reported.csv"), parse_dates=["period_end"])
gal["series"] = gal.note.str.split(",").str[0]
gal = gal.pivot_table(index="period_end", columns="series", values="reported_value", aggfunc="first")
mkt_hkd = mkt * 7.80
gshare = gal.ggr / mkt_hkd.reindex(gal.index) * 100
gratio = gal.net_revenue / mkt_hkd.reindex(gal.index) * 100
mratio = dm.ratio * 100


def moves(s, nm):
    s = s.dropna()
    q = s.diff()[s.index.to_series().diff().dt.days.between(80, 100)]
    rel = (s / s.shift(1) - 1)[q.index] * 100
    for tag, a, r in (("all", q, rel), ("ex 2020-23", EX(q), EX(rel))):
        print(f"  {nm:40s} [{tag:10s}] n={len(a):2d} level {s.min():5.1f}-{s.max():5.1f}%  mean abs move {a.abs().mean():4.2f} pp"
              f" (max {a.abs().max():4.2f}); relative move mean {r.abs().mean():4.1f}% (max {r.abs().max():4.1f}%)")


moves(mratio, "Melco Macau revenue / market GGR")
moves(mratio[mratio.index >= "2018-01-01"], "Melco Macau revenue / market, 2018 on")
moves(gratio, "Galaxy net revenue / market GGR")
moves(gshare, "Galaxy GGR / market GGR (its share)")

# ---------------- lead
lead = (df.release - df.index).dt.days
print(f"\nDays from quarter end to Melco's earnings release: median {lead.median():.0f}, min {lead.min():.0f}, max {lead.max():.0f}")
for qq in (1, 2, 3, 4):
    print(f"  Q{qq}: median {lead[lead.index.quarter == qq].median():.0f}")
