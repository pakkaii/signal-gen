"""Okuma quarterly orders against JMTBA monthly machine tool orders.

Reads reported.csv / data/okuma_quarters.csv (single-quarter orders, derived from year-to-date figures),
data/okuma_halves.csv (Japan / overseas split by half year), data/jmtba_monthly.csv (final monthly figures and
posting dates), data/jmtba_prelim.csv (preliminary monthly figures) and prints every result in results.md.

Target: year-on-year growth of Okuma's quarterly orders (this quarter against the same quarter a year earlier,
both from the same release). Forecasts use only data posted before Okuma's release date (same day = not used).

Run order: get_data.py, parse_jmtba.py, parse_sokuhou.py, build_reported.py, then this script.
"""
import os, sys, math
import numpy as np
import pandas as pd
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")

oq = pd.read_csv(os.path.join(D, "okuma_quarters.csv"), parse_dates=["period_end", "release_date"])
hv = pd.read_csv(os.path.join(D, "okuma_halves.csv"), parse_dates=["first_published"])
fin = pd.read_csv(os.path.join(D, "jmtba_monthly.csv"), parse_dates=["final_post_date"]).set_index("month")
pre = pd.read_csv(os.path.join(D, "jmtba_prelim.csv"), parse_dates=["prelim_post_date", "archive_capture"]).set_index("month")
fc = pd.read_csv(os.path.join(D, "okuma_order_forecasts.csv"), parse_dates=["made_on"])


def months_of(pe):
    """the three calendar months of the quarter ending at period end pe"""
    p = pd.Period(pe, "M")
    return [str(p - 2), str(p - 1), str(p)]


def mkey(m, k):
    y, mm = map(int, m.split("-"))
    return f"{y - k}-{mm:02d}"


# ---------- 1. preliminary against final ----------
both = pre.join(fin[["total", "domestic", "foreign"]], rsuffix="_final", how="inner")
print("=== Preliminary (速報) against final (確報), months with both:", len(both))
for c in ("total", "domestic", "foreign"):
    d = (both[c] / both[c + "_final"] - 1) * 100
    print(f"  {c:8s}: mean abs diff {d.abs().mean():.2f}%, largest {d.abs().max():.2f}%")
pl = pre.dropna(subset=["prelim_post_date"])
lagp = [(r.prelim_post_date - (pd.Period(m, 'M').end_time.normalize())).days for m, r in pl.iterrows()]
lagf = [(r.final_post_date - (pd.Period(m, 'M').end_time.normalize())).days for m, r in fin.dropna(subset=["final_post_date"]).iterrows()]
print(f"  preliminary posted {min(lagp)} to {max(lagp)} days after month end (median {np.median(lagp):.0f}), from {len(lagp)} stated dates")
print(f"  final posted {min(lagf)} to {max(lagf)} days after month end (median {np.median(lagf):.0f}), from {len(lagf)} stated dates")
PRELIM_MAX_LAG = max(lagp)


# ---------- 2. build the signal for each Okuma quarter ----------
def avail(m, R, col):
    """value of JMTBA month m (column col) as it could be known before date R, and how"""
    if m not in fin.index:
        return None, "missing"
    f = fin.loc[m]
    if pd.notna(f.final_post_date) and f.final_post_date < R:
        return f[col], "final"
    month_end = pd.Period(m, "M").end_time.normalize()
    if m in pre.index:
        p = pre.loc[m]
        posted = p.prelim_post_date if pd.notna(p.prelim_post_date) else None
        if posted is not None and posted >= R:
            return None, "not yet"
        return p[col], "prelim"
    # no copy of the preliminary: the preliminary is posted within PRELIM_MAX_LAG days of month end, so it was
    # public; the final figure stands in for it (preliminary and final differ by well under 1% on average)
    if (R - month_end).days > PRELIM_MAX_LAG:
        return f[col], "final as stand-in for prelim"
    return None, "not yet"


rows = []
for i, r in oq.iterrows():
    ms = months_of(r.period_end)
    R = r.release_date
    rec = {"period_end": r.period_end, "release": R, "fy": r.fy, "q": r.q, "okuma": r.reported_value,
           "okuma_prior": r.prior_year_value, "g": r.reported_value / r.prior_year_value - 1}
    how = []
    for col in ("total", "domestic", "foreign"):
        cur = 0.0
        for m in ms:
            v, h = avail(m, R, col)
            if v is None:
                cur = np.nan
            else:
                cur += v
            if col == "total":
                how.append(h)
        ya = sum(fin.loc[mkey(m, 1), col] for m in ms)
        rec[f"M_{col}"] = cur
        rec[f"M_{col}_ya"] = ya
        rec[f"M_{col}_final"] = sum(fin.loc[m, col] for m in ms)
        rec[f"mg_{col}"] = cur / ya - 1
    rec["third_month_source"] = how[2]
    rec["third_month_final_post"] = fin.loc[ms[2], "final_post_date"]
    rec["third_month_prelim_post"] = pre.loc[ms[2], "prelim_post_date"] if ms[2] in pre.index else pd.NaT
    # strict version: only final figures posted before the release; if the third month is missing,
    # use the growth of the months that are in
    ok = [m for m in ms if pd.notna(fin.loc[m, "final_post_date"]) and fin.loc[m, "final_post_date"] < R]
    rec["strict_months"] = len(ok)
    rec["mg_strict"] = sum(fin.loc[m, "total"] for m in ok) / sum(fin.loc[mkey(m, 1), "total"] for m in ok) - 1 if ok else np.nan
    rows.append(rec)
q = pd.DataFrame(rows).sort_values("period_end").reset_index(drop=True)
q["share"] = q.okuma / q.M_total_final  # Okuma's orders as a share of the JMTBA total (final figures)

# ---------- 3. forecasts ----------
q["S1_last_growth"] = q.g.shift(1)  # same year-on-year growth as last quarter
q["S2_year_ago"] = 0.0  # same as a year ago
q["F1_market_growth"] = q.mg_total  # = market total times Okuma's share a year ago
q["F2_last_q_share"] = q.share.shift(1) * q.M_total / q.okuma_prior - 1
q["F1s_market_growth_strict"] = q.mg_strict


def half_of(fy, qn):
    return (fy, 1 if qn in (1, 2) else 2)


def half_months(fy, h):
    start = pd.Period(f"{fy - 1}-04", "M") if h == 1 else pd.Period(f"{fy - 1}-10", "M")
    return [str(start + k) for k in range(6)]


hvi = hv.set_index(["fy", "half"])
F3, F4, F5, W = [], [], [], []
for i, r in q.iterrows():
    R = r.release
    # F3: domestic and foreign market growth, weighted by Okuma's Japan share in the half holding the base quarter
    bh = half_of(r.fy - 1, r.q)
    if bh in hvi.index and hvi.loc[bh, "first_published"] < R:
        w = hvi.loc[bh, "japan"] / hvi.loc[bh, "total"]
        F3.append(w * r.mg_domestic + (1 - w) * r.mg_foreign)
        W.append(w)
    else:
        F3.append(np.nan)
        W.append(np.nan)
    # F4: Okuma's share of JMTBA domestic and of JMTBA foreign in the latest half published before the release
    known = hv[hv.first_published < R]
    if len(known):
        lh = known.sort_values(["fy", "half"]).iloc[-1]
        hm = half_months(lh.fy, lh.half)
        sJ = lh.japan / sum(fin.loc[m, "domestic"] for m in hm)
        sO = lh.overseas / sum(fin.loc[m, "foreign"] for m in hm)
        F4.append((sJ * r.M_domestic + sO * r.M_foreign) / r.okuma_prior - 1)
    else:
        F4.append(np.nan)
    # F5: straight line between market growth and Okuma growth, fitted on quarters released earlier
    past = q[(q.release < R) & q.g.notna() & q.mg_total.notna()]
    if len(past) >= 8:
        b, a = np.polyfit(past.mg_total, past.g, 1)
        F5.append(a + b * r.mg_total)
    else:
        F5.append(np.nan)
q["F3_split_growth"] = F3
q["F4_split_share"] = F4
q["F5_fitted_line"] = F5
q["w_japan"] = W

SIG = ["F1_market_growth", "F2_last_q_share", "F3_split_growth", "F4_split_share", "F5_fitted_line", "F1s_market_growth_strict"]
SIMPLE = ["S1_last_growth", "S2_year_ago"]
for c in SIG + SIMPLE:
    q["miss_" + c] = (q[c] - q.g).abs() * 100

test = q[q.S1_last_growth.notna()].copy()
test["year"] = test.period_end.dt.year
print("\n=== Okuma quarters:", len(q), q.period_end.min().date(), "to", q.period_end.max().date(),
      "| tested (simple forecast available):", len(test), test.period_end.min().date(), "to", test.period_end.max().date())
print("third-month JMTBA figure used:", test.third_month_source.value_counts().to_dict())

# ---------- 4. seasonality ----------
fyt = q.groupby("fy").okuma.agg(["sum", "count"])
full = fyt[fyt["count"] == 4].index
seas = q[q.fy.isin(full)].groupby("q").apply(lambda d: (d.okuma / d.fy.map(fyt["sum"])).mean() * 100, include_groups=False)
print("\n=== Seasonality: average share of the fiscal year's orders by fiscal quarter (%):", seas.round(1).to_dict())

# ---------- 5. scoring ----------
CUTS = {
    "All quarters": lambda d: d,
    "Without 2020-2023": lambda d: d[~d.year.between(2020, 2023)],
    "2017-2019": lambda d: d[d.year.between(2017, 2019)],
    "2020-2023": lambda d: d[d.year.between(2020, 2023)],
    "2024 on": lambda d: d[d.year >= 2024],
    "Last 10 quarters": lambda d: d.tail(10),
}


def score(d, sig, simple):
    d = d[d[sig].notna() & d[simple].notna()]
    if not len(d):
        return None
    ms, mb = d["miss_" + sig], d["miss_" + simple]
    wins = int((ms < mb).sum())
    losses = int((ms > mb).sum())
    p = stats.binomtest(wins, wins + losses, 0.5).pvalue if wins + losses else float("nan")
    return dict(n=len(d), wins=wins, mean_sig=ms.mean(), mean_simple=mb.mean(), med_sig=ms.median(), med_simple=mb.median(), p=p)


print("\n=== Simple forecasts against each other (misses in percentage points of growth)")
for cut, f in CUTS.items():
    d = f(test)
    print(f"  {cut:18s} n={len(d):2d}  last quarter's growth {d.miss_S1_last_growth.mean():5.1f}  same as a year ago {d.miss_S2_year_ago.mean():5.1f}")

print("\n=== Each signal forecast against each simple forecast")
print("  (wins = quarters the signal forecast was closer; misses are mean / median absolute misses in pp)")
summary = []
for sig in SIG:
    for simple in SIMPLE:
        for cut, f in CUTS.items():
            s = score(f(test), sig, simple)
            if s:
                summary.append(dict(signal=sig, simple=simple, cut=cut, **s))
                print(f"  {sig:26s} vs {simple:15s} {cut:18s} {s['wins']:2d} of {s['n']:2d}  mean {s['mean_sig']:5.1f} vs {s['mean_simple']:5.1f}"
                      f"  median {s['med_sig']:5.1f} vs {s['med_simple']:5.1f}  sign-test p {s['p']:.3f}")
pd.DataFrame(summary).to_csv(os.path.join(HERE, "summary.csv"), index=False)

# ---------- 6. correlations ----------
print("\n=== Correlation of JMTBA growth with Okuma growth (year-on-year, i.e. changes against changes)")
for cut in ("All quarters", "Without 2020-2023", "Last 10 quarters"):
    d = CUTS[cut](test)
    print(f"  {cut:18s} total {d.mg_total.corr(d.g):.2f}  domestic {d.mg_domestic.corr(d.g):.2f}  foreign {d.mg_foreign.corr(d.g):.2f}"
          f"  | change in growth vs change in growth {d.mg_total.diff().corr(d.g.diff()):.2f}")

# ---------- 7. Okuma's share of the JMTBA total ----------
print("\n=== Okuma's quarterly orders as a share of the JMTBA total (final figures)")
sh = q.share * 100
dq = sh.diff().abs()
dy = (sh - sh.shift(4)).abs()
print(f"  range {sh.min():.1f}% to {sh.max():.1f}%, mean {sh.mean():.1f}%")
print(f"  quarter-to-quarter move: mean {dq.mean():.2f} pp ({(dq / sh.shift(1)).mean() * 100:.1f}% of level), largest {dq.max():.2f} pp")
print(f"  move against the same quarter a year earlier: mean {dy.mean():.2f} pp ({(dy / sh.shift(4)).mean() * 100:.1f}% of level), largest {dy.max():.2f} pp")
for y, d in q.assign(year=q.period_end.dt.year).groupby("year"):
    print(f"   {y}: " + "  ".join(f"{pe:%b}: {s * 100:.1f}%" for pe, s in zip(d.period_end, d.share)))
print("  By half: Okuma Japan orders / JMTBA domestic, Okuma overseas / JMTBA foreign, Japan share of Okuma's orders")
for _, h in hv.iterrows():
    hm = half_months(h.fy, h.half)
    if all(m in fin.index for m in hm):
        dsum = sum(fin.loc[m, "domestic"] for m in hm)
        fsum = sum(fin.loc[m, "foreign"] for m in hm)
        print(f"   FY{h.fy} H{h.half}: domestic share {h.japan / dsum * 100:5.1f}%  foreign share {h.overseas / fsum * 100:5.1f}%  Japan in Okuma {h.japan / h.total * 100:5.1f}%")

# ---------- 8. lead ----------
print("\n=== Lead: Okuma release against JMTBA posting dates for the quarter's third month")
t = q.copy()
t["days_after_qend"] = (t.release - t.period_end).dt.days
t["final_minus_release"] = (t.third_month_final_post - t.release).dt.days
t["prelim_lead"] = (t.release - t.third_month_prelim_post).dt.days
print(f"  Okuma releases {t.days_after_qend.min()} to {t.days_after_qend.max()} days after quarter end (median {t.days_after_qend.median():.0f})")
fk = t.dropna(subset=["third_month_final_post"])
print(f"  third month's final figure posted BEFORE Okuma's release in {(fk.final_minus_release < 0).sum()} of {len(fk)} quarters, "
      f"same day {(fk.final_minus_release == 0).sum()}, after {(fk.final_minus_release > 0).sum()}")
pk = t.dropna(subset=["prelim_lead"])
print(f"  preliminary posting date known for {len(pk)} quarters: lead {pk.prelim_lead.min()} to {pk.prelim_lead.max()} days (median {pk.prelim_lead.median():.0f})")
print(f"  using the preliminary lag range (all months): lead about {t.days_after_qend.median() - np.median(lagp):.0f} days at the median")
print("  quarter, release, final posted, preliminary posted, source used:")
for _, r in t.iterrows():
    fp = r.third_month_final_post.date() if pd.notna(r.third_month_final_post) else "?"
    pp = r.third_month_prelim_post.date() if pd.notna(r.third_month_prelim_post) else "?"
    print(f"   {r.period_end.date()}  release {r.release.date()}  final {fp}  prelim {pp}  [{r.third_month_source}]")

# ---------- 9. Okuma's own full-year order forecasts (context) ----------
print("\n=== Okuma's own second-half order forecast (full-year forecast in the half-year sheet minus first-half actual)")
hs = fc[fc.kind == "half-year sheet"]
gm = []
for _, f in hs.iterrows():
    h1 = hvi.loc[(f.forecast_fy, 1), "total"] if (f.forecast_fy, 1) in hvi.index else np.nan
    h2 = hvi.loc[(f.forecast_fy, 2), "total"] if (f.forecast_fy, 2) in hvi.index else np.nan
    h2p = hvi.loc[(f.forecast_fy - 1, 2), "total"] if (f.forecast_fy - 1, 2) in hvi.index else np.nan
    if pd.notna(h2) and pd.notna(h2p):
        gf, ga = (f.orders_forecast - h1) / h2p - 1, h2 / h2p - 1
        gm.append(abs(gf - ga) * 100)
        print(f"  FY{f.forecast_fy} H2: forecast growth {gf * 100:6.1f}%  actual {ga * 100:6.1f}%")
print(f"  mean miss {np.mean(gm):.1f} pp over {len(gm)} halves")

# ---------- 10. quarter-by-quarter file ----------
cols = ["period_end", "release", "okuma", "okuma_prior", "g", "M_total", "mg_total", "mg_domestic", "mg_foreign", "share",
        "third_month_source"] + SIMPLE + SIG
q[cols].to_csv(os.path.join(HERE, "comparison.csv"), index=False, float_format="%.4f")
print("\nwrote comparison.csv and summary.csv")
