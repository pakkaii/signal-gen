"""Sands China: does Macau's monthly gaming revenue (DICJ) forecast the year-on-year growth of
Sands China's quarterly total net revenues and its casino revenue?

Reads data/dicj_YYYY.xml, reported_wide.csv (from build_reported.py), and for the share
comparison ../c_galaxy/reported.csv and ../c_melco/comparison.csv.

Figures (US$ million, from each quarter's Las Vegas Sands earnings release):
  net    = Sands China total net revenues. From Q3 2016 the release's segment row "Macao
           Operations" (exact to US$1m; it matches the "Sands China Ltd. Consolidated" headline
           to within rounding outside 2020-2022); before that the headline (US$0.01bn) and its
           stated % change, which the company computes from unrounded figures.
  casino = casino revenue summed over the Macao property tables.
Target: year-on-year growth, current against the year-ago value printed in the same release.

Forecasts of growth in quarter q (2 signal versions per figure):
  (a) "market growth":        Sands China grows as fast as the market's GGR, year on year.
  (b) "last quarter's share": market GGR in q x (figure / market GGR) in q-1, turned into growth
      against the year-ago figure.
Simple forecasts:
  (s1) "same year-on-year growth as last quarter"
  (s2) "same as a year ago" (growth 0)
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

# ---------------- market (same reader as studies/c_galaxy and c_melco)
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
w = pd.read_csv(os.path.join(HERE, "reported_wide.csv"), parse_dates=["period_end", "release_date"]).set_index("period_end")
df = pd.DataFrame(index=w.index)
use_ops = w.macao_ops.notna()
df["net"] = np.where(use_ops, w.macao_ops, w.scl_net)
df["net_ya"] = np.where(use_ops, w.macao_ops_ya, w.scl_net_ya)
df["net_g"] = np.where(use_ops, w.macao_ops / w.macao_ops_ya - 1, w.scl_pct / 100)
df["casino"], df["casino_ya"] = w.casino, w.casino_ya
df["casino_g"] = w.casino / w.casino_ya - 1
df["ggr"], df["ggr_ya"] = w.ggr, w.ggr_ya
df["release"] = w.release_date
df = df.join(mkt, how="left")
df["mkt_ya"] = mkt.reindex(df.index - pd.offsets.QuarterEnd(4)).values
print(f"Reported quarters: {len(df)} ({df.index.min().date()} to {df.index.max().date()}); "
      f"net from 'Macao Operations' row in {int(use_ops.sum())}, from SCL headline in {int((~use_ops).sum())}")

# check: SCL headline against the Macao Operations row
chk = w[use_ops & w.scl_net.notna()]
d = (chk.scl_net / chk.macao_ops - 1) * 100
dn = d[(d.index.year < 2020) | (d.index.year > 2023)]
print(f"SCL headline vs 'Macao Operations' row: outside 2020-2023 mean abs gap {dn.abs().mean():.2f}% (max {dn.abs().max():.2f}%); "
      f"2020-2023 max {d.abs().max():.1f}%")
both = w[use_ops & w.scl_pct.notna()]
gap = (both.macao_ops / both.macao_ops_ya - 1) * 100 - both.scl_pct
print(f"Stated SCL % change vs 'Macao Operations' growth (n={len(gap)}): mean abs gap {gap.abs().mean():.2f} pp, max {gap.abs().max():.2f} pp")

# restatements: year-ago value in release q against the value first reported a year earlier
for fig in ("net", "casino"):
    prev = lag(df[fig], 4)
    r = (df[fig + "_ya"] / prev - 1) * 100
    big = r[r.abs() > 1]
    print(f"{fig}: year-ago value differs >1% from the value first reported in {len(big)} quarters: "
          + ", ".join(f"{i.date()} {v:+.1f}%" for i, v in big.items()))

EX = lambda x: x[(x.index.year < 2020) | (x.index.year > 2023)]
CUTS = (("all quarters", lambda t: t),
        ("without 2020-2023", EX),
        ("2015-2019", lambda t: t[t.index.year <= 2019]),
        ("without Q1 2020 to Q2 2024", lambda t: t[(t.index.year <= 2019) | (t.index >= "2024-09-30")]),
        ("last 10 quarters (Q2 2024 on)", lambda t: t[t.index >= "2024-06-30"]),
        ("last 9 quarters (Q3 2024 on)", lambda t: t[t.index >= "2024-09-30"]))
summary = []


def run(fig, label):
    d = pd.DataFrame(index=df.index)
    d["g"] = df[fig + "_g"]
    d["gm"] = df.mkt / df.mkt_ya - 1
    d["ratio"] = df[fig] / df.mkt
    d["f_mkt"] = d.gm
    d["f_share"] = df.mkt * lag(d.ratio, 1) / df[fig + "_ya"] - 1
    d["f_s1"] = lag(d.g, 1)
    d["f_s2"] = 0.0
    t = d[d.index >= "2015-01-01"].dropna(subset=["g", "f_mkt", "f_share", "f_s1"])
    print(f"\n=== {label}: year-on-year growth; misses in percentage points (pp) ===")
    for name, fn in CUTS:
        s = fn(t)
        print(f"[{name}] {len(s)} quarters ({s.index.min().date()} to {s.index.max().date()}); correlation market growth vs "
              f"{fig} growth {np.corrcoef(s.gm, s.g)[0, 1]:.2f}")
        for f, nm in (("f_mkt", "(a) market growth"), ("f_share", "(b) last quarter's share")):
            e = (s.g - s[f]).abs() * 100
            for sf, snm in (("f_s1", "same growth as last qtr"), ("f_s2", "same as a year ago")):
                en = (s.g - s[sf]).abs() * 100
                k = int((e < en).sum())
                p = binomtest(k, len(s), 0.5, alternative="greater").pvalue
                print(f"   {nm:26s} vs {snm:24s}: closer {k:2d} of {len(s):2d} (sign-test p {p:.3f})  "
                      f"avg miss {e.mean():6.1f} vs {en.mean():6.1f}  median {e.median():5.1f} vs {en.median():5.1f}")
                summary.append((label, name, nm, snm, k, len(s), round(e.mean(), 1), round(en.mean(), 1),
                                round(e.median(), 1), round(en.median(), 1), round(p, 3)))
    return d


dn_ = run("net", "Total net revenues")
dc_ = run("casino", "Casino revenue")
pd.DataFrame(summary, columns=["figure", "cut", "signal", "simple", "signal_closer", "quarters", "avg_miss_signal",
                               "avg_miss_simple", "median_signal", "median_simple", "sign_p"]).to_csv(
    os.path.join(HERE, "summary.csv"), index=False)

out = pd.DataFrame({"market_growth%": dn_.gm, "net_growth%": dn_.g, "net_f_share%": dn_.f_share,
                    "net_f_s1%": dn_.f_s1, "casino_growth%": dc_.g, "casino_f_share%": dc_.f_share,
                    "casino_f_s1%": dc_.f_s1}).mul(100).round(1)
out["net_ratio%"] = (dn_.ratio * 100).round(2)
out["casino_ratio%"] = (dc_.ratio * 100).round(2)
out["ggr_share%"] = (df.ggr / df.mkt * 100).round(2)
out["net_usd_m"] = df.net
out["release"] = df.release.dt.date
out.to_csv(os.path.join(HERE, "comparison.csv"))
print("\n=== Quarter by quarter (growth %, forecasts %, ratios to market GGR %) ===")
print(out.to_string())

# ---------------- share moves: Sands China against Galaxy and Melco
print("\n=== How much the share moves each quarter ===")
gal = pd.read_csv(os.path.join(HERE, "..", "c_galaxy", "reported.csv"), parse_dates=["period_end"])
gal["series"] = gal.note.str.split(",").str[0]
gal = gal.pivot_table(index="period_end", columns="series", values="reported_value", aggfunc="first")
mkt_hkd = mkt * 7.80
gshare = gal.ggr / mkt_hkd.reindex(gal.index) * 100
mel = pd.read_csv(os.path.join(HERE, "..", "c_melco", "comparison.csv"), index_col=0, parse_dates=True)["macau_ratio%"]
sshare = df.ggr / df.mkt * 100


def moves(s, nm, start=None):
    s = s.dropna()
    if start:
        s = s[s.index >= start]
    q = s.diff()[s.index.to_series().diff().dt.days.between(80, 100)]
    rel = (s / s.shift(1) - 1)[q.index] * 100
    yy = (s - lag(s, 4)).dropna()
    for tag, a, r, y4 in (("all", q, rel, yy), ("ex 2020-23", EX(q), EX(rel), EX(yy))):
        lv = s if tag == "all" else EX(s)
        print(f"  {nm:44s} [{tag:10s}] n={len(a):2d} level {lv.min():5.1f}-{lv.max():5.1f}%  mean abs move {a.abs().mean():4.2f} pp"
              f" (max {a.abs().max():4.2f}); relative {r.abs().mean():4.1f}% (max {r.abs().max():4.1f}%); "
              f"vs year earlier {y4.abs().mean():4.2f} pp")


for start in (None, "2018-01-01"):
    print(f"-- from {start or 'start of each series'}")
    moves(sshare, "Sands China rebuilt GGR / market GGR", start)
    moves(dn_.ratio * 100, "Sands China net revenue / market GGR", start)
    moves(dc_.ratio * 100, "Sands China casino revenue / market GGR", start)
    moves(gshare, "Galaxy GGR / market GGR", start)
    moves(mel, "Melco Macau revenue / market GGR", start)
print("Sands China rebuilt GGR share by year (mean of quarters):")
print(sshare.groupby(sshare.index.year).mean().round(1).to_string())

# ---------------- lead
lead = (df.release - df.index).dt.days
lead = lead[lead.index >= "2015-01-01"]
print(f"\nDays from quarter end to the LVS earnings release (2015 on): median {lead.median():.0f}, min {lead.min():.0f}, max {lead.max():.0f}")
for qq in (1, 2, 3, 4):
    print(f"  Q{qq}: median {lead[lead.index.quarter == qq].median():.0f}")
