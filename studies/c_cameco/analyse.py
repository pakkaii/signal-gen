"""Do Cameco's published month-end spot and long-term uranium prices forecast its average
realized price per pound each quarter? And does Cameco's own sensitivity table already give
the number away?

Reads reported.csv, data/uranium_prices.csv and data/releases_*.csv (for the sensitivity
tables). Prints the results. Run from the project folder:
    .venv/Scripts/python -I studies/c_cameco/analyse.py
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import lsq_linear

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

rep = pd.read_csv(HERE / "reported.csv", parse_dates=["period_end", "release_date"])
rep["q"] = rep.period_end.dt.to_period("Q")
rep = rep.set_index("q").sort_index()

# Month-end prices. Older rows are dated the 1st of the month but hold that month's end value.
px = pd.read_csv(DATA / "uranium_prices.csv", parse_dates=["date"])
px["m"] = px.date.dt.to_period("M")
px = px.groupby("m")[["spot", "long_term"]].last()
qp = px.groupby(px.index.asfreq("Q")).mean()          # quarter average of the 3 month-ends
qend_spot = px.groupby(px.index.asfreq("Q")).spot.last()  # spot at the last month-end of the quarter

# Signal blocks for quarter q: current quarter, the previous 4 quarters, and 5 to 12 quarters back.
S, L = qp.spot, qp.long_term
blocks = pd.DataFrame({
    "spot_now": S, "spot_last4": S.shift(1).rolling(4).mean(), "spot_5to12": S.shift(5).rolling(8).mean(),
    "lt_now": L, "lt_last4": L.shift(1).rolling(4).mean(), "lt_5to12": L.shift(5).rolling(8).mean()})
df = rep[["reported_value", "release_date"]].join(blocks, how="left").dropna()
df["last"] = df.reported_value.shift(1)
df = df.dropna()
BL = list(blocks.columns)


def fit(tr):
    """Non-negative weights on the price blocks plus a free constant."""
    X = np.column_stack([np.ones(len(tr)), tr[BL].values])
    lb = [-np.inf] + [0] * len(BL)
    return lsq_linear(X, tr.reported_value.values, bounds=(lb, [np.inf] * (len(BL) + 1))).x


def run(d, min_train=16, exclude_covid=False):
    d = d[~((d.index.year >= 2020) & (d.index.year <= 2023))] if exclude_covid else d
    out = []
    for i in range(min_train, len(d)):
        beta = fit(d.iloc[:i])
        r = d.iloc[i]
        f = beta[0] + beta[1:] @ r[BL].values.astype(float)
        out.append({"q": str(d.index[i]), "actual": r.reported_value, "sig": f, "naive": r["last"]})
    o = pd.DataFrame(out)
    o["miss_sig"] = (o.sig - o.actual).abs()
    o["miss_naive"] = (o.naive - o.actual).abs()
    return o, beta


def show(name, o, beta):
    n, win = len(o), int((o.miss_sig < o.miss_naive).sum())
    c = np.corrcoef(o.sig - o.naive, o.actual - o.naive)[0, 1]
    print(f"\n== {name}: tested {n} quarters ({o.q.iloc[0]} to {o.q.iloc[-1]})")
    print(f"  signal beats 'same as last quarter': {win} of {n} ({win / n:.0%})")
    print(f"  average miss, US$/lb: signal {o.miss_sig.mean():.2f}, simple {o.miss_naive.mean():.2f}")
    print(f"  correlation of forecast change with actual change: {c:.2f}")
    print("  last fitted weights: constant {:.2f}; ".format(beta[0])
          + ", ".join(f"{b}={w:.3f}" for b, w in zip(BL, beta[1:])))
    return win, n


o_all, b_all = run(df)
show("All quarters", o_all, b_all)
o_ex, b_ex = run(df, exclude_covid=True)
show("Without 2020 to 2023", o_ex, b_ex)

d = rep.reported_value.diff()
print(f"\nCorrelation of quarter change in realized price with change in quarter-average spot: "
      f"{d.corr(S.diff().reindex(d.index)):.2f}, with long-term price: {L.diff().reindex(d.index).corr(d):.2f}")
print(f"Typical quarter-to-quarter move in realized price: {d.abs().mean():.2f} US$/lb; "
      f"in quarter-average spot: {S.diff().abs().loc['2015':].mean():.2f}")

# ---------- Cameco's own sensitivity table ----------
# Each report shows the expected average realized price for the year under spot prices of
# $20 to $140 (later $40 to $160). For quarter q of year Y, use the table in the previous
# quarter's report (published during quarter q, so before q's own results), row for year Y,
# read at the spot price of q's last month-end.
rel = pd.concat(pd.read_csv(p) for p in sorted(DATA.glob("releases_*.csv")))
rel["q"] = pd.to_datetime(rel.quarter_end).dt.to_period("Q")
tables = {}
for r in rel.itertuples():
    for cell in (r.sens_current_year, r.sens_next_year, r.sens_note):
        if not isinstance(cell, str):
            continue
        for m in re.finditer(r"(20\d\d)\D{0,8}?(?:row:\s*|\|spot:|\s+spot:)((?:\d+=\d+;?)+)", cell):
            pts = sorted((int(a), int(b)) for a, b in re.findall(r"(\d+)=(\d+)", m.group(2)))
            tables.setdefault(r.q, {})[int(m.group(1))] = pts

rows = []
for q in rep.index:
    prev = q - 1
    t = tables.get(prev, {}).get(q.year)
    if not t or q not in qend_spot.index:
        continue
    xs, ys = zip(*t)
    tab = float(np.interp(qend_spot[q], xs, ys))
    rows.append({"q": str(q), "actual": rep.reported_value[q], "table": tab,
                 "last": rep.reported_value.get(prev, np.nan)})
tb = pd.DataFrame(rows).dropna()
tb = tb.merge(o_all[["q", "sig"]], on="q", how="left")
tb["miss_table"] = (tb.table - tb.actual).abs()
tb["miss_last"] = (tb["last"] - tb.actual).abs()
tb["miss_sig"] = (tb.sig - tb.actual).abs()
both = tb.dropna(subset=["sig"])
print(f"\n== Cameco's own table (previous report, read at quarter-end spot): {len(tb)} quarters")
print(f"  table beats 'same as last quarter': {int((tb.miss_table < tb.miss_last).sum())} of {len(tb)}; "
      f"average miss {tb.miss_table.mean():.2f} vs {tb.miss_last.mean():.2f}")
print(f"  on the {len(both)} quarters where the price signal was also tested: table miss "
      f"{both.miss_table.mean():.2f}, signal miss {both.miss_sig.mean():.2f}, simple {both.miss_last.mean():.2f}; "
      f"table closer than signal in {int((both.miss_table < both.miss_sig).sum())} of {len(both)}")
ex = both[~both.q.str[:4].astype(int).between(2020, 2023)]
print(f"  same, without 2020 to 2023 ({len(ex)} quarters): table {ex.miss_table.mean():.2f}, "
      f"signal {ex.miss_sig.mean():.2f}, simple {ex.miss_last.mean():.2f}")
# a blend: the average of the table reading and the price-signal forecast
both = both.assign(blend=(both.table + both.sig) / 2)
print(f"  average of table and signal: miss {(both.blend - both.actual).abs().mean():.2f}")

# ---------- lead ----------
rep["days"] = (rep.release_date - rep.period_end).dt.days
print(f"\nDays from quarter end to results: median {rep.days.median():.0f} "
      f"(Q1-Q3 {rep.days[rep.index.quarter < 4].median():.0f}, Q4 {rep.days[rep.index.quarter == 4].median():.0f}), "
      f"range {rep.days.min()} to {rep.days.max()}")

print("\nQuarter by quarter (all quarters), US$/lb:")
print(o_all.merge(tb[["q", "table"]], on="q", how="left").round(2).to_string(index=False))
o_all.to_csv(DATA / "comparison.csv", index=False)
tb.to_csv(DATA / "table_check.csv", index=False)
