"""Second working, written apart from score.py: rebuilds the main forecast and the plain rivals with pandas and compares."""
import sys, pathlib, pandas as pd, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
pr = pd.read_csv(H / "data/prices.csv", dtype={"month": str})
pr["v"] = pr.price * pr.join_factor
m = pr.groupby("month").v.mean()
idx = [f"{a.year}{a.month:02d}" for a in pd.period_range("2016-01", "2026-12", freq="M")]
m = m.reindex(idx).interpolate(limit=2, limit_area="inside")
fx = pd.read_csv(H / "data/eurofxref-hist.zip", usecols=["Date", "USD", "CNY"], na_values="N/A").dropna()
fx["month"] = fx.Date.str[:7].str.replace("-", "")
fx = (fx.USD / fx.CNY).groupby(fx.month).mean()
d = pd.DataFrame({"p": m})
d["tax"] = np.select([d.index < "201805", d.index < "201904"], [1.17, 1.16], 1.13)
d["half"] = [f"{i[:4]}H{1 if i[4:] <= '06' else 2}" for i in d.index]
d["usd"] = d.p / d.tax * fx.reindex(d.index)
d["cny"] = d.p / d.tax
P = d.groupby("half")[["usd", "cny"]].agg(lambda x: x.mean() if x.notna().all() else np.nan)
rev = pd.read_csv(H / "revenue.csv").fillna({"gold_revenue": 0}).set_index(["company", "period"])
ton = pd.read_csv(H / "tonnes.csv").fillna({"gold_sum": 0}).set_index(["company", "period"])
prev = lambda p: f"{p[:4]}H1" if p[5] == "2" else f"{int(p[:4]) - 1}H2"
bad = n = 0
for (c, p), t in ton.iterrows():
    if (c, p) not in S.FC:
        print("no forecast:", c, p)
        continue
    b = rev.loc[(c, prev(p))]
    cur = "usd" if c == "MMC" else "cny"
    k = P[cur][p] / P[cur][prev(p)] if P[cur].notna()[prev(p)] else 1
    base = (b.revenue - b.gold_revenue) * t.tonnes / t.tonnes_last_half
    for name, v in (("main", base * k + t.gold_sum), ("B last half's average price x new tonnes", base + t.gold_sum),
                    ("A last half x price", (b.revenue - b.gold_revenue) * k + t.gold_sum), ("A last half [gold not split out]", b.revenue)):
        n += 1
        if abs(v / S.FC[(c, p)][name] - 1) > 1e-6:
            bad += 1
            print("differs", c, p, name, v, S.FC[(c, p)][name])
print(n, "forecasts worked out twice,", bad, "differ")
al = {"2017H1": "2017-08-10", "2023H2": "2024-03-07", "2025H1": "2025-08-07", "2025H2": "2026-02-16", "2026H1": "2026-08-06"}
for p, a in al.items():
    print("profit alert", p, a, "after forecast date", ton.loc[("MMC", p)].forecast_date, ":", a > ton.loc[("MMC", p)].forecast_date)
print(P.round(1).to_string())
