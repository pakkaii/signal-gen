"""Independent rescoring, written from frozen_choices.json; score.py is neither read nor imported here.
Inputs: exports.csv, revenue.csv, guidance.csv. The printed table of out_first.txt is used only for the comparison at the end."""
import pandas as pd, numpy as np, re
m = pd.read_csv("exports.csv"); m["q"] = m.month.str[:4] + "Q" + ((m.month.str[5:].astype(int) + 2) // 3).astype(str); m["pos"] = (m.month.str[5:].astype(int) - 1) % 3
m["usd"] = m.export_usd_fob / 1e6; full = m.groupby("q").filter(lambda d: len(d) == 3)
X = full.groupby("q").usd.sum(); GP = full.groupby("q").gold_price_usd_oz.mean(); X2 = full[full.pos < 2].groupby("q").usd.sum()
w = m.usd.where(m.pos < 2, m.usd / 2) + (m.usd.shift(1) / 2).where(m.pos == 0, 0); XL = w[m.q.isin(X.index)].groupby(m.q).sum(min_count=3)
r = pd.read_csv("revenue.csv"); D = r.pivot(index="period", columns="measure", values="value"); rel = r[r.measure == "metal_sales"].set_index("period").release_date.pipe(pd.to_datetime)
S, SO, PO = D.metal_sales, D.oz_sold, D.oz_produced; g = pd.read_csv("guidance.csv").set_index("year").brazil_output_guidance_oz
I = list(D.index); roll = lambda s: s.rolling(4).sum().shift(1); P = GP[I] / 1e6
T = pd.DataFrame({"MAIN": X * roll(S) / roll(X.where(S.notna())), "S1": X * (S / X).shift(1), "S2": XL * roll(S) / roll(XL.where(S.notna())), "S3": X, "T2": X2 * roll(S) / roll(X2.where(S.notna())),
  "R1": S.shift(1), "R2": S.shift(4), "R3": S.shift(4) * S.shift(1) / S.shift(5), "R4": SO.shift(1) * P, "R5": SO.shift(4) * P, "R6": SO.rolling(4).mean().shift(1) * P, "R7": PO.shift(1) * P}).loc[I]
for p in I:
    y, k = int(p[:4]), int(p[5])
    if y in g.index:
        T.loc[p, "R8"] = g[y] / 4 * P[p]; T.loc[p, "R9"] = (g[y] - sum(PO[f"{y}Q{j}"] for j in range(1, k))) / (5 - k) * P[p]
T = T["2018Q1":]; A = S[T.index]; E = T.div(A, axis=0).sub(1).abs(); yr = T.index.str[:4].astype(int); out = ~((yr >= 2020) & (yr <= 2023))
R = ["R1", "R2", "R3", "R4", "R5", "R6", "R7"]; c = E[out].dropna(subset=R); rank = (c[R].mean() * 100).sort_values(); H = rank.index[0]
print("quarters counted:", out.sum(), list(T.index[out])); print("ranking on", len(c), "quarters:", rank.round(2).to_dict(), "-> hardest", H)
def line(n, k, a="MAIN"):
    d = E[k].dropna(subset=[n, a]); print(f"  {a} v {n}: won {(d[a] < d[n]).sum()} of {len(d)}, miss {100*d[a].mean():.2f} v {100*d[n].mean():.2f}")
L8 = np.arange(len(T)) >= len(T) - 8
for nm, k in (("counted", out), ("last 8", L8), ("2018-19", yr < 2020), ("2024 on", yr >= 2024), ("2020-23", ~out), ("all", yr > 0)):
    print(nm); [line(n, k) for n in [H, "R4"] + ([] if nm in ("2018-19",) else ["R8", "R9"])]
print("side versions, counted"); [line(H, out, a) for a in ("S1", "S2", "S3", "T2")]
f = E[out]; won, a, b = (f.MAIN < f[H]).sum(), f.MAIN.mean(), f[H].mean(); l = E[L8]
v = "worth building" if won >= .7 * len(f) and (l.MAIN < l[H]).sum() >= 5 and a < b else "caution" if a <= .9 * b and won >= .5 * len(f) else "skip"
gd = f.dropna(subset=["R8"]); best = gd[["R8", "R9"]].mean().idxmin(); ok = gd.MAIN.mean() < gd[best].mean() and (gd.MAIN < gd[best]).sum() >= len(gd) / 2
print(f"verdict before the guidance rule: {v}; better guidance rival {best}, beaten there: {ok}")
qe = pd.PeriodIndex(T.index, freq="Q").end_time.normalize(); day = (qe + pd.Timedelta(days=8)); ld = (rel[T.index].values - day.values).astype("timedelta64[D]").astype(int)
print("lead from the 8th: middle", np.median(ld), "shortest", ld.min(), "| earliest day of month released:", rel[T.index].dt.day.min(), "| previous report out before the 8th, always:", bool((rel.shift(1)[T.index[1:]].values < day[1:].values).all()))
up = np.sign(T.sub(S.shift(1)[T.index], axis=0)).eq(np.sign(A - S.shift(1)[T.index]), axis=0)[out]; print("direction right:", up.MAIN.sum(), "hardest", up[H].sum())
bad = 0; n = 0
for q, rp, fm, _, hd in re.findall(r"^(20\d\dQ\d)\s+(\d{2,3}\.\d)\s+([\d.]+)\s+([+-][\d.]+)%\s+([\d.]+)", open("out_first.txt").read(), re.M):
    n += 1; d = max(abs(float(rp) - A[q]), abs(float(fm) - T.MAIN[q]), abs(float(hd) - T[H][q])); bad += d > .0501
    if d > .0501: print("DIFFERS", q, rp, A[q], fm, T.MAIN[q], hd, T[H][q])
o = open("out_first.txt").read().split("SIDE VIEW")[0].split("-- outside 2020-23 (19)")[1].split("--")[0]; names = dict(zip(re.findall(r"^\s+(\w+)\s+[\d.]+%", o, re.M), re.findall(r"^\s+\w+\s+([\d.]+)%", o, re.M)))
for k, x in names.items():
    mine = {"T_two_months": "T2"}.get(k, k if k == "MAIN" else k[:2]); y = 100 * E[out][mine].mean(); bad += abs(y - float(x)) > .006
    if abs(y - float(x)) > .006: print("DIFFERS", k, x, y)
print(n, "quarters and", len(names), "average misses compared with out_first.txt; differences:", bad)
