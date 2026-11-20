"""Study 3: does EU gas storage against normal explain the European gas price?

Reads data/ (made by get_data.py) and prints all results used in results.md.
"""
import json
import pathlib

import numpy as np
import pandas as pd
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
pd.set_option("display.width", 200)

EU27 = ["BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT",
        "CY", "LV", "LT", "LU", "HU", "MT", "NL", "AT", "PL", "PT", "RO", "SI",
        "SK", "FI", "SE"]


def eurostat_frame(path):
    """Turn a Eurostat JSON-stat file into a time x (geo or stk_flow) frame."""
    j = json.loads(path.read_text(encoding="utf-8"))
    ids, size, val = j["id"], j["size"], j["value"]
    cats = [sorted(j["dimension"][d]["category"]["index"].items(), key=lambda a: a[1])
            for d in ids]
    rows = []
    for flat, x in val.items():
        flat = int(flat)
        idx = []
        for s in reversed(size):
            idx.append(flat % s)
            flat //= s
        idx = idx[::-1]
        rows.append({d: cats[k][idx[k]][0] for k, d in enumerate(ids)} | {"v": x})
    return pd.DataFrame(rows)


# ---------- 1. Storage: EU-27 working gas stock, end of month ----------
c = eurostat_frame(DATA / "eurostat_nrg_stk_gasm_countries.json")
wide = c.pivot_table(index="time", columns="geo", values="v")
wide.index = pd.PeriodIndex(wide.index, freq="M")
eu = wide.reindex(columns=EU27)
# Countries that hold meaningful storage (peak over 1 bcm) must all be present
big = [g for g in EU27 if eu[g].max() > 1000]
ok = eu[big].notna().all(axis=1)
eu_sum = eu.sum(axis=1, min_count=1)[ok]
print("Countries with >1 bcm storage:", big)
print("EU-27 sum available:", eu_sum.index.min(), "to", eu_sum.index.max(), len(eu_sum), "months")
agg = wide["EU27_2020"].dropna()
both = agg.index.intersection(eu_sum.index)
diff = (eu_sum[both] - agg[both]).abs() / agg[both]
print(f"Check vs Eurostat's own EU27 total ({len(both)} months): max abs diff {diff.max():.2%}")
cg = eurostat_frame(DATA / "eurostat_nrg_stk_gasm_EU27.json")
cg = cg[cg.stk_flow == "STKCL_CG"].set_index("time")["v"]
print("EU cushion gas (reported separately) recent:", cg.dropna().iloc[-1].round(0), "mcm;",
      "lowest national-territory stock:", eu_sum.min().round(0), "mcm in", eu_sum.idxmin(),
      "-> national-territory stock excludes cushion gas, so it is working gas")

stock = eu_sum / 1000.0  # bcm, end of month
# Average stock during the month ~ mean of last month's close and this month's close
avg = ((stock + stock.shift(1)) / 2).dropna()
avg = avg[avg.index.year >= 2014]

# ---------- 2. Gap against normal for that calendar month ----------
def normal(series, min_years):
    out = {}
    for p in series.index:
        prev = [pd.Period(year=p.year - k, month=p.month, freq="M") for k in range(1, 6)]
        vals = [series[q] for q in prev if q in series.index]
        out[p] = np.mean(vals) if len(vals) >= min_years else np.nan
    return pd.Series(out)

norm_trail = normal(avg, 1)          # previous 1 to 5 years (5 from 2019)
gap = (avg - norm_trail).dropna()     # bcm above (+) or below (-) normal
gap_pct = (avg / norm_trail - 1).dropna() * 100
# Alternative "normal": same-month mean of all other years 2014-2025 (uses hindsight)
clim = avg[avg.index.year <= 2025].groupby(avg[avg.index.year <= 2025].index.month).mean()
gap_alt = avg - np.array([clim[m] for m in avg.index.month])

# ---------- 3. Price ----------
x = pd.read_excel(DATA / "CMO-Historical-Data-Monthly.xlsx", sheet_name="Monthly Prices",
                  header=None)
hdr = x.iloc[4].astype(str)
col = hdr[hdr.str.strip() == "Natural gas, Europe"].index[0]
print("Pink Sheet column:", x.iloc[4, col], x.iloc[5, col])
p = x.iloc[6:, [0, col]].dropna()
p.columns = ["m", "price"]
p = p[p.m.astype(str).str.match(r"^\d{4}M\d{2}$")]
p.index = pd.PeriodIndex([f"{s[:4]}-{s[5:]}" for s in p.m.astype(str)], freq="M")
price = pd.to_numeric(p.price, errors="coerce").dropna()
print("Price available:", price.index.min(), "to", price.index.max())

df = pd.DataFrame({"gap": gap, "gap_pct": gap_pct, "gap_alt": gap_alt,
                   "stock": avg, "price": price}).dropna(subset=["gap", "price"])
df = df[df.index.year >= 2015]
df["lnp"] = np.log(df.price)
print("Analysis window:", df.index.min(), "to", df.index.max(), len(df), "months\n")

# ---------- 4. Fits ----------
def fit(d, y="price", xcol="gap"):
    r = stats.linregress(d[xcol], d[y])
    return r


def row(label, d, xcol="gap", y="price"):
    r = fit(d, y, xcol)
    dd = d[[xcol, y]].diff().dropna()
    rc = stats.linregress(dd[xcol], dd[y])
    return {"sample": label, "months": len(d), "corr": round(r.rvalue, 2),
            "R2": round(r.rvalue ** 2, 2), "slope per bcm": round(r.slope, 3),
            "p": f"{r.pvalue:.3g}", "R2 of monthly changes": round(rc.rvalue ** 2, 2),
            "corr changes": round(rc.rvalue, 2)}


yrs = df.index.year
samples = {
    "2015 to latest (all)": df,
    "without 2020-2023": df[(yrs < 2020) | (yrs > 2023)],
    "without 2021-2023": df[(yrs < 2021) | (yrs > 2023)],
    "2015-2019 only": df[yrs <= 2019],
    "2024 to latest only": df[yrs >= 2024],
    "2020-2023 only": df[(yrs >= 2020) & (yrs <= 2023)],
}
for xcol, ttl in [("gap", "PRICE ($/mmbtu) vs GAP (bcm, normal = previous 1-5 yrs)"),
                  ("gap_pct", "PRICE vs GAP (% of normal)"),
                  ("gap_alt", "PRICE vs GAP (bcm, normal = 2014-2025 same-month mean)")]:
    print("==", ttl)
    print(pd.DataFrame([row(k, v, xcol) for k, v in samples.items()]).to_string(index=False))
    print()
print("== LOG PRICE vs GAP (bcm)")
print(pd.DataFrame([row(k, v, "gap", "lnp") for k, v in samples.items()]).to_string(index=False))
print()

# Gap from 2019 only (when the full 5-year normal exists)
d19 = df[yrs >= 2019]
y19 = d19.index.year
print("== Robustness: only months with a full 5-year normal (2019 on)")
print(pd.DataFrame([row("2019 to latest", d19),
                    row("2019 + 2024-on (no 2020-23)", d19[(y19 < 2020) | (y19 > 2023)])]
                   ).to_string(index=False))
print()

# Does today's gap point to the price change over the next 3 months?
fwd = (np.log(price.shift(-3)) - np.log(price)).rename("fwd3")
dl = df.join(fwd).dropna(subset=["fwd3"])
ly = dl.index.year
print("== Lead test: gap this month vs % price change over next 3 months")
for lab, d in [("all", dl), ("without 2020-2023", dl[(ly < 2020) | (ly > 2023)])]:
    rr = stats.linregress(d.gap, d.fwd3)
    print(f"  {lab}: months {len(d)}, corr {rr.rvalue:.2f}, R2 {rr.rvalue**2:.2f}, p {rr.pvalue:.3g}")
print()

# Yearly summary
ys = df.groupby(df.index.year).agg(gap_bcm=("gap", "mean"), price=("price", "mean"),
                                   stock_bcm=("stock", "mean")).round(2)
print("== Yearly averages\n", ys.to_string(), "\n")

# ---------- 5. Biggest misses ----------
r = fit(df)
df["fitted"] = r.intercept + r.slope * df.gap
df["miss"] = df.price - df.fitted
print(f"Full-sample line: price = {r.intercept:.2f} + {r.slope:.3f} x gap(bcm)")
top = df.reindex(df.miss.abs().sort_values(ascending=False).index).head(12)
print("== 12 biggest misses, full-sample line")
print(top[["stock", "gap", "price", "fitted", "miss"]].round(2).to_string(), "\n")

calm = samples["without 2020-2023"]
rc = fit(calm)
df["fitted_calm"] = rc.intercept + rc.slope * df.gap
df["miss_calm"] = df.price - df.fitted_calm
print(f"Calm-years line (no 2020-23): price = {rc.intercept:.2f} + {rc.slope:.3f} x gap(bcm)")
cm = df[(yrs < 2020) | (yrs > 2023)]
top2 = cm.reindex(cm.miss_calm.abs().sort_values(ascending=False).index).head(8)
print("== 8 biggest misses inside the calm years, calm-years line")
print(top2[["stock", "gap", "price", "fitted_calm", "miss_calm"]].round(2).to_string(), "\n")

print("== Full monthly table")
print(df[["stock", "gap", "gap_pct", "price", "miss"]].round(2).to_string())
