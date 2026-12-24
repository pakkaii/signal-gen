"""Independent rescoring, written from frozen_choices.json; score.py is neither read nor imported here.
Inputs: revenue.csv, sold.csv, prices.csv and the saved trade files data/2603_*.json (not committed; the town's monthly rows are copied to review_exports.csv, used when the files are absent)."""
import pandas as pd, numpy as np, json, glob, os, re
if glob.glob("data/2603_*.json"):
    x = [(int(t["year"]) * 12 + int(t["monthNumber"]) - 1, float(t["metricFOB"]), float(t["metricKG"])) for f in sorted(glob.glob("data/2603_*.json")) for t in json.load(open(f, encoding="utf-8"))["data"]["list"] if t["noMunMinsgUf"] == "Alto Horizonte - GO"]
    x = pd.DataFrame(x, columns=["m", "usd", "kg"]); x["month"] = [f"{m//12}-{m%12+1:02d}" for m in x.m]; x[["month", "usd", "kg"]].to_csv("review_exports.csv", index=False, float_format="%.0f", lineterminator="\n")
e = pd.read_csv("review_exports.csv"); e.index = pd.PeriodIndex(e.month, freq="M"); assert e.index.is_unique
p = pd.read_csv("prices.csv"); p.index = pd.PeriodIndex([f"{y}-{m:02d}" for y, m in zip(p.year, p.month)], freq="M")
M = p[["copper", "gold"]].join(e[["usd", "kg"]]).fillna({"usd": 0, "kg": 0}); q = M.index.asfreq("Q"); full = pd.period_range("2015Q1", "2026Q3", freq="Q")
sm = lambda s: s.groupby(q).sum().reindex(full); av = lambda s: s.groupby(q).mean().reindex(full)
U, K, CU, AU = sm(M.usd), sm(M.kg), av(M.copper), av(M.gold); END = M.copper.groupby(q).last().reindex(full)
read = lambda f: pd.read_csv(f).assign(k=lambda d: pd.PeriodIndex(d.period, freq="Q")).set_index("k")
R0, Z = read("revenue.csv"), read("sold.csv"); S = R0.value.astype(float).reindex(full); I = Z.index
def scaled(x, base=None):
    """x times (sum of revenue / sum of x) over the last four quarters already reported, fewer at the start"""
    b = x.where(S.notna()); return x * S.rolling(4, min_periods=1).sum().shift(1) / b.rolling(4, min_periods=1).sum().shift(1)
def repriced(monthly):
    now = sm(monthly / M.copper * END.reindex(q).values); return now + .75 * now.shift(1) * (CU / END.shift(1) - 1)
T = {"D4": scaled(U), "T4": scaled(K * CU), "D4R": scaled(repriced(M.usd)), "DG": S.shift(1) * U / U.shift(1), "L": S.shift(1), "Y": S.shift(4), "YG": S.shift(4) * S.shift(1) / S.shift(5), "P": S.shift(1) * CU / CU.shift(1)}
ct, oz, pr = (Z[c].reindex(full).astype(float) for c in ("cu_sold_t", "au_sold_oz", "cu_produced_t"))
T["PM"] = S.shift(1) * (ct.shift(1) * CU + oz.shift(1) * AU) / (ct.shift(1) * CU.shift(1) + oz.shift(1) * AU.shift(1))
c = repriced(M.copper); T["PR"] = S.shift(1) * c / c.shift(1); T["A4P"] = scaled(CU)
mid = ((Z.guide_low + Z.guide_high) / 2).reindex(full); G = {}
for k in I:
    n = k.quarter; out4 = pr[k] if n == 4 else (mid[k] - sum(pr[k - j] for j in range(1, n))) / (5 - n)
    past = [j for j in pd.period_range(k - 4, k - 1, freq="Q") if j in I]; G[k] = out4 * CU[k] * S[past].sum() / (pr[past] * CU[past]).sum() if past else np.nan
T["G"] = pd.Series(G).reindex(full); T = pd.DataFrame(T)["2019Q4":]; A = S[T.index]; E = T.div(A, axis=0).sub(1).abs() * 100
OWN = ["D4", "T4", "D4R", "DG"]; RIV = [k for k in T if k not in OWN]; yr = T.index.year; out = (yr < 2020) | (yr > 2023); L8 = np.arange(len(T)) >= len(T) - 8
print("counted:", out.sum(), [str(k) for k in T.index[out]])
for nm, k in (("counted", out), ("2024 on", yr > 2023), ("last 8", L8), ("2020-23", ~out), ("all", yr > 0)):
    print(nm, {c: f"{E[c][k].mean():.1f}" + ("" if E[c][k].notna().all() else f" ({E[c][k].notna().sum()}q)") for c in T}); print("   D4 won against", {r: f"{(E.D4[k] < E[r][k]).sum()}/{E[r][k].notna().sum()}" for r in RIV})
m = E[out][RIV]; h = m.dropna(axis=1).mean().idxmin(); h11 = m[1:].mean().idxmin(); won = (E.D4 < E[h])[out].sum(); a, b = E.D4[out].mean(), E[h][out].mean(); l = (E.D4 < E[h])[L8].sum()
print("hardest of those on all counted quarters:", h, "| on the 11:", h11, "| own versions v hardest:", {o: int((E[o] < E[h])[out].sum()) for o in OWN})
print("verdict:", "worth building" if won >= .7 * out.sum() and l >= 5 and a < b else "caution" if a <= .9 * b and won >= .5 * out.sum() else "skip", "|", {r: ("not beaten" if not (a <= .9 * m[r].mean() and won >= 0) else "beaten by 10%") for r in RIV if m[r].notna().all()})
rel = pd.to_datetime(R0.release_date); ld = [(rel[k] - (k.end_time.normalize() + pd.Timedelta(days=15))).days for k in T.index]; print("lead from day 15: middle", np.median(ld), "shortest", min(ld), "| last report out before day 15:", all(rel[k - 1] < k.end_time + pd.Timedelta(days=15) for k in T.index))
bad = n = 0; txt = open("out_first.txt").read(); head = re.search(r"^period reported (.*?) \(", txt, re.M)[1].split()
for l in re.findall(r"^20\d\dQ\d .*", txt, re.M):
    v = l.split(); k = pd.Period(v[0], "Q")
    for c, s, t in zip(["value"] + head, v[1:], [A[k]] + [T[c][k] for c in head]):
        n += 1; no = s == "-" and pd.isna(t) or s != "-" and abs(float(s) - t / 1e6) <= .0501
        if not no: bad += 1; print("DIFFERS", k, c, s, t / 1e6)
print(n, "printed values compared with out_first.txt; differences:", bad)
