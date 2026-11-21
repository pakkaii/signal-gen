"""Vale: do Brazil's monthly iron ore exports (Comex Stat) forecast Vale's quarterly iron ore sales?

Reads data/ (through signals.py) and reported_wide.csv (from build_reported.py). Prints results.

Figures (thousand tonnes, from Vale's own releases; growth = this quarter against the year-ago
value printed in the same release, so each growth rate is on one basis):
  total   = iron ore fines + pellets sold (fines include third-party purchases, exclude ROM)
  fines, pellets separately
  prod    = iron ore production as headlined in the production report (definition changes over
            time; growth uses the year-ago value in the same report)
Signals (million tonnes, quarterly sums of monthly exports):
  vale     = Vale-dominated states and ports (Para and Maranhao via Sao Luis, Espirito Santo and
             Minas Gerais via Vitoria/Tubarao)
  vale_itg = vale + Minas Gerais and Rio de Janeiro via Itaguai (shared with CSN and others)
  brazil   = national total
  pw       = IMF PortWatch estimated dry-bulk export tonnes at Tubarao + Itaqui + Guaiba (2019 on)
Forecasts of growth in quarter q:
  (a) "export growth": growth = signal growth year on year
  (b) "last quarter's ratio": level = signal_q x (figure / signal) in q-1
Simple forecasts:
  (s1) "same year-on-year growth as last quarter"   (s2) "same as a year ago" (growth 0)
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import binomtest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import signals  # noqa: E402

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)

w = pd.read_csv(os.path.join(HERE, "reported_wide.csv"))
w["q"] = pd.PeriodIndex(w.q, freq="Q")
w = w.set_index("q").sort_index()

cm = signals.comex_monthly()
sq = signals.quarterly(cm)
pw = signals.portwatch_quarterly()
sig = sq.join(pw, how="left")

SIGNALS = {  # figure -> {signal name: column}
    "total": {"vale": "vale_all", "vale_itg": "vale_itaguai_all", "brazil": "brazil_all",
              "pw": "pw_vale_t", "vale_lag": "vale_all_lag", "brazil_lag": "brazil_all_lag"},
    "fines": {"vale": "vale_fines", "vale_itg": "vale_itaguai_fines", "brazil": "brazil_fines"},
    "pellets": {"vale": "vale_pellets", "brazil": "brazil_pellets"},
    "prod": {"vale": "vale_all", "brazil": "brazil_all"},
}
EXCL = lambda q: 2020 <= q.year <= 2023  # noqa: E731


def table(fig, s):
    """Quarter-by-quarter forecasts of growth (percent) for one figure and one signal column."""
    rows = []
    for q in w.index:
        cur, ya = w.at[q, fig], w.at[q, fig + "_ya"]
        if pd.isna(cur) or pd.isna(ya) or q < pd.Period("2015Q1", "Q"):
            continue
        g = 100 * (cur / ya - 1)
        r = dict(q=q, actual=g)
        pq = q - 1
        if pq in w.index and not pd.isna(w.at[pq, fig]) and not pd.isna(w.at[pq, fig + "_ya"]):
            r["s1"] = 100 * (w.at[pq, fig] / w.at[pq, fig + "_ya"] - 1)
        r["s2"] = 0.0
        if q in sig.index and (q - 4) in sig.index and sig.at[q - 4, s] > 0:
            r["a"] = 100 * (sig.at[q, s] / sig.at[q - 4, s] - 1)
        if q in sig.index and pq in sig.index and pq in w.index and sig.at[pq, s] > 0 \
                and not pd.isna(w.at[pq, fig]):
            lvl = sig.at[q, s] * w.at[pq, fig] / sig.at[pq, s]
            r["b"] = 100 * (lvl / ya - 1)
        rows.append(r)
    return pd.DataFrame(rows).set_index("q")


def score(t, f, simple):
    t = t.dropna(subset=[f, simple, "actual"])
    if len(t) == 0:
        return None
    ef, es = (t[f] - t.actual).abs(), (t[simple] - t.actual).abs()
    wins = int((ef < es).sum())
    return dict(n=len(t), wins=wins, pct=100 * wins / len(t), miss_f=ef.mean(), miss_s=es.mean(),
                med_f=ef.median(), med_s=es.median(),
                p=binomtest(wins, len(t), 0.5, alternative="greater").pvalue)


ERAS = {
    "all": lambda q: True,
    "without 2020-23": lambda q: not EXCL(q),
    "2015-19": lambda q: q.year <= 2019,
    "2020-23": EXCL,
    "2024 on": lambda q: q.year >= 2024,
}

print("=" * 100)
print("REPORTED FIGURES (thousand tonnes) and release lags")
print(w[["fines", "fines_ya", "pellets", "pellets_ya", "total", "total_ya", "prod", "prod_ya",
         "first_date", "days_first", "days_results"]].to_string())
print("\nDays from quarter end to first publication of the sales figures: median %.0f, range %d-%d"
      % (w.days_first.median(), w.days_first.min(), w.days_first.max()))
for era, f in ERAS.items():
    x = w[[f(q) for q in w.index]]
    print(f"  {era:16s} median {x.days_first.median():.0f} days (n={len(x)})")

# ------------------------------------------------------------------ share and gap
print("=" * 100)
print("VALE'S SHARE OF BRAZIL'S IRON ORE EXPORTS, AND THE GAP BETWEEN EXPORTS AND SALES (Mt)")
j = pd.DataFrame({"vale_sales": w.total / 1000, "vale_route": sig.vale_all,
                  "vale_itg": sig.vale_itaguai_all, "brazil": sig.brazil_all,
                  "itaguai": sig.itaguai_all}).dropna(subset=["vale_sales", "brazil"])
j["route_share_of_brazil"] = 100 * j.vale_route / j.brazil
j["sales_over_brazil"] = 100 * j.vale_sales / j.brazil
j["gap_sales_minus_route"] = j.vale_sales - j.vale_route
j["ratio_sales_route"] = j.vale_sales / j.vale_route
j["ratio_change_q"] = j.ratio_sales_route.diff()
yr = j.groupby(j.index.year)[["vale_sales", "vale_route", "vale_itg", "brazil"]].sum()
yr["route %"] = 100 * yr.vale_route / yr.brazil
yr["sales/brazil %"] = 100 * yr.vale_sales / yr.brazil
print(yr.round(1).to_string())
print("\nQuarterly ratio of Vale sales to Vale-route exports: mean %.3f, sd %.3f; average absolute "
      "quarter-to-quarter move %.3f (%.1f%% of level)"
      % (j.ratio_sales_route.mean(), j.ratio_sales_route.std(), j.ratio_change_q.abs().mean(),
         100 * j.ratio_change_q.abs().mean() / j.ratio_sales_route.mean()))
r2 = j.vale_sales / j.brazil
print("Quarterly ratio of Vale sales to national exports: mean %.3f, sd %.3f; average move %.3f "
      "(%.1f%% of level)" % (r2.mean(), r2.std(), r2.diff().abs().mean(),
                             100 * r2.diff().abs().mean() / r2.mean()))
print("Gap (sales minus Vale-route exports), Mt: mean %.1f, min %.1f, max %.1f; "
      "average absolute change in the gap q/q %.1f"
      % (j.gap_sales_minus_route.mean(), j.gap_sales_minus_route.min(),
         j.gap_sales_minus_route.max(), j.gap_sales_minus_route.diff().abs().mean()))
yy = pd.DataFrame({"sales_g": 100 * (w.total / w.total_ya - 1),
                   "route_g": 100 * (sig.vale_all / sig.vale_all.shift(4) - 1)}).dropna()
yy["diff"] = yy.sales_g - yy.route_g
print("Year-on-year growth, sales minus Vale-route exports (pp): mean %.1f, mean absolute %.1f"
      % (yy["diff"].mean(), yy["diff"].abs().mean()))
print(j[["vale_sales", "vale_route", "brazil", "gap_sales_minus_route",
         "ratio_sales_route"]].round(2).tail(12).to_string())

# ------------------------------------------------------------------ forecasts
print("=" * 100)
print("FORECAST COMPARISON (growth misses in percentage points)")
summ = []
detail = {}
for fig, sigs in SIGNALS.items():
    for sname, col in sigs.items():
        t = table(fig, col)
        detail[(fig, sname)] = t
        for f in ["a", "b"]:
            for simple in ["s1", "s2"]:
                for era, sel in ERAS.items():
                    x = t[[sel(q) for q in t.index]]
                    sc = score(x, f, simple)
                    if sc:
                        summ.append(dict(fig=fig, signal=sname, fc=f, vs=simple, era=era, **sc))
                for k in (9, 10):
                    x = t.dropna(subset=[f, "actual"]).iloc[-k:]
                    sc = score(x, f, simple)
                    if sc:
                        summ.append(dict(fig=fig, signal=sname, fc=f, vs=simple,
                                         era=f"last {k}", **sc))
S = pd.DataFrame(summ)
S.to_csv(os.path.join(HERE, "summary.csv"), index=False)
for fig in SIGNALS:
    print(f"\n--- figure: {fig}")
    x = S[(S.fig == fig) & S.era.isin(["all", "without 2020-23", "2015-19", "2024 on", "last 9"])]
    print(x.assign(res=lambda d: d.wins.astype(str) + "/" + d.n.astype(str) + " " +
                   d.miss_f.round(1).astype(str) + " vs " + d.miss_s.round(1).astype(str))
          .pivot_table(index=["signal", "fc", "vs"], columns="era", values="res", aggfunc="first")
          [["all", "without 2020-23", "2015-19", "2024 on", "last 9"]].to_string())
print("\nVersions tried (figure x signal x forecast):",
      S.groupby(["fig", "signal", "fc"]).ngroups)

# correlation of signal growth with figure growth
print("\nCorrelation of signal growth (a) with figure growth")
for (fig, sname), t in detail.items():
    out = []
    for era, sel in ERAS.items():
        x = t[[sel(q) for q in t.index]].dropna(subset=["a", "actual"])
        if len(x) > 4:
            out.append(f"{era} {x.a.corr(x.actual):.2f} (n={len(x)})")
    print(f"  {fig:8s} {sname:9s} " + "; ".join(out))

# split version for total: fines forecast + pellets forecast, each from its own signal
print("\nSplit version for total (fines from fines exports, pellets from pellets exports), vale route")
tf, tp = detail[("fines", "vale")], detail[("pellets", "vale")]
rows = []
for q in tf.index.intersection(tp.index):
    ya_f, ya_p = w.at[q, "fines_ya"], w.at[q, "pellets_ya"]
    r = dict(q=q, actual=100 * (w.at[q, "total"] / w.at[q, "total_ya"] - 1),
             s1=detail[("total", "vale")].s1.get(q, np.nan), s2=0.0)
    for f in ["a", "b"]:
        if not (pd.isna(tf.at[q, f]) or pd.isna(tp.at[q, f])):
            lvl = ya_f * (1 + tf.at[q, f] / 100) + ya_p * (1 + tp.at[q, f] / 100)
            r[f] = 100 * (lvl / (ya_f + ya_p) - 1)
    rows.append(r)
ts = pd.DataFrame(rows).set_index("q")
detail[("total", "vale_split")] = ts
for f in ["a", "b"]:
    for simple in ["s1", "s2"]:
        line = []
        for era, sel in list(ERAS.items()) + [("last 9", None)]:
            x = ts.dropna(subset=[f]).iloc[-9:] if sel is None else ts[[sel(q) for q in ts.index]]
            sc = score(x, f, simple)
            if sc:
                line.append(f"{era}: {sc['wins']}/{sc['n']} {sc['miss_f']:.1f} vs {sc['miss_s']:.1f}")
                summ.append(dict(fig="total", signal="vale_split", fc=f, vs=simple, era=era, **sc))
        print(f"  ({f}) vs {simple}: " + "; ".join(line))
pd.DataFrame(summ).to_csv(os.path.join(HERE, "summary.csv"), index=False)

# quarter-by-quarter table for the main version
main = detail[("total", "vale")].copy()
main["route_Mt"] = sig.vale_all
main["sales_Mt"] = w.total / 1000
main.round(1).to_csv(os.path.join(HERE, "comparison.csv"))
print("\nQuarter by quarter, total sales, Vale-route signal (growth %):")
print(main.round(1).to_string())

# ------------------------------------------------------------------ guidance
print("=" * 100)
print("ANNUAL PRODUCTION GUIDANCE: fourth quarter implied by the guidance in the Q3 report "
      "(midpoint minus nine-month production) against the export forecast")
# guidance standing in each third-quarter production report (text quoted in results.md);
# guidance_mentions.csv lists every guidance sentence found by build_reported.py
GUIDE_Q3 = {2021: (315, 335, "2021-10-20"), 2022: (310, 320, "2022-10-18"),
            2024: (323, 330, "2024-10-16"), 2025: (325, 335, "2025-10-22")}
rows = []
tp, tv = detail[("prod", "brazil")], detail[("prod", "vale")]
for y, (lo, hi, d) in GUIDE_Q3.items():
    q3, q4 = pd.Period(f"{y}Q3", "Q"), pd.Period(f"{y}Q4", "Q")
    ytd = w.at[q3, "prod_ytd"]
    if q4 in w.index and not pd.isna(w.at[q4, "prod"]):
        act_l, ya = w.at[q4, "prod"], w.at[q4, "prod_ya"]
    else:   # 4Q24 report is page images: use the year-ago column of the 4Q25 report
        act_l, ya = w.at[q4 + 4, "prod_ya"], w.at[q4 - 4, "prod"]
    implied = (lo + hi) / 2 * 1000 - ytd
    sig_b = sig.brazil_all
    rows.append(dict(year=y, guidance=f"{lo}-{hi} Mt ({d})", nine_months=ytd,
                     implied_q4=round(implied), actual_q4=act_l,
                     guide_growth=round(100 * (implied / ya - 1), 1),
                     actual_growth=round(100 * (act_l / ya - 1), 1),
                     export_brazil=round(100 * (sig_b[q4] / sig_b[q4 - 4] - 1), 1),
                     export_vale=round(100 * (sig.vale_all[q4] / sig.vale_all[q4 - 4] - 1), 1)))
G = pd.DataFrame(rows)
G["miss_guide"] = (G.guide_growth - G.actual_growth).abs()
G["miss_brazil"] = (G.export_brazil - G.actual_growth).abs()
G["miss_vale"] = (G.export_vale - G.actual_growth).abs()
G["miss_same_as_year_ago"] = G.actual_growth.abs()
print(G.to_string(index=False))
print("average misses (pp): guidance %.1f, national exports %.1f, Vale-route exports %.1f, "
      "same as a year ago %.1f" % (G.miss_guide.mean(), G.miss_brazil.mean(), G.miss_vale.mean(),
                                   G.miss_same_as_year_ago.mean()))
