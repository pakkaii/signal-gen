"""Later checks: the main forecasts and five of the simple ones worked out again with plain pandas, from the same tables, without score.py. Prints misses only."""
import pandas as pd, pathlib
D = pathlib.Path(__file__).resolve().parent / "data"; q = lambda s: pd.PeriodIndex(s, freq="Q")
r = pd.read_csv(D / "revenue.csv", parse_dates=["results_date"]); r.index = q(r.quarter); c = pd.read_csv(D / "counts.csv", parse_dates=["printed"]); c["p"] = q(c.quarter)
u = pd.read_csv(D / "unproven.csv", parse_dates=["printed"]); u["p"] = q(u.quarter)
t = pd.read_csv(D / "targets.csv", parse_dates=["printed"]); old = pd.read_csv(D / "forecasts.csv").set_index("quarter")

def one(p, n, on):
    R = r[r.results_date < on].revenue; last = R.index.max(); four = [last - i for i in range(4)]; seen = c[c.printed <= on].sort_values("printed").groupby("p").flats.last()
    per = R[four].sum() / seen[four].sum(); a4 = R[four].mean(); ya = R[p - 4]; T = t[(t.year == p.year) & (t.printed <= on)].sort_values("printed").low
    before = [x for x in pd.period_range(f"{p.year}Q1", p, freq="Q") if x < p]; left = None
    if len(T):
        known = [x for x in before if x in R.index]
        if last < pd.Period(f"{p.year}Q1", "Q"): known = []          # nothing of the year reported: whole year, four parts
        if known == before or not known: left = (T.iloc[-1] - sum(seen[x] for x in known)) / (4 - len(known)) * per
    return dict(ours=n * per, last=R[last], year_ago=ya, average_of_4=a4, half_year_ago_half_4=(ya + a4) / 2, target_else_average=left if left else a4)

def tell(C, title):
    X = pd.DataFrame({p: one(p, n, on) for p, n, on in C}).T.astype(float); a = r.revenue[X.index]
    print(f"\n{title}: {len(a)} quarters")
    for k in X: e = (X[k] - a).abs(); print(f"  {k:24s} miss {100 * e.mean() / a.mean():5.1f}% of the average quarter, {100 * (e / a).mean():5.1f}% of the quarter; ours nearer in {int(((X.ours - a).abs() < e).sum())}")
    return X

N = c[c.kind == "notice"].sort_values("printed").groupby("p").last(); N = N[(N.index >= "2024Q1")]
main = [(p, x.flats, x.printed) for p, x in N.iterrows()]
X = tell(main, "proven notices"); d = [abs(X.ours[p] - old.ours[str(p)]) for p in X.index]; print(f"  largest difference from score.py: {max(d):.4f} million zloty")
tell([(p, x.flats, x.printed) for p, x in u.set_index("p").iterrows()] + main, "with January to March 2024, notice not proven")

import score as z, statistics as st                                # from here on score.py is used, for views it did not print
C = [r for r in z.cases() if z.out23(r["q"])]; m = st.mean(r["a"] for r in C); pct = lambda v, k: 100 * (st.mean(v) / m if k else st.mean(a / r["a"] for a, r in zip(v, C)))
own = [abs(r["ours"] - r["a"]) for r in C]
print("\nrental-fund contracts (score.py left these out: known contracts in fewer than 90% of the quarters). Where none was known, the same forecast without them:")
for n, b in (("average of last 4 + change in rental-fund contracts", "average of last 4"), ("year ago + change in rental-fund contracts", "year ago"), ("target (even split), else average of last 4, + change in rental-fund contracts", "target (even split), else average of last 4"), ("half year ago, half last 4, + change in rental-fund contracts", "half year ago, half last 4")):
    v = [abs((r["simple"].get(n) if r["simple"].get(n) is not None else r["simple"][b]) - r["a"]) for r in C]; print(f"  {n:80s} miss {pct(v, 1):5.1f}% of the average quarter, {pct(v, 0):5.1f}% of the quarter; ours nearer in {sum(a < b for a, b in zip(own, v))}")
v = [abs((r.get("with_funds") or r["ours"]) - r["a"]) for r in C]; print(f"  ours with the same correction: miss {pct(v, 1):.1f}% and {pct(v, 0):.1f}%")
e = [(r["ours"] - r["a"]) for r in C]; print(f"ours too low in {sum(x < 0 for x in e)} of {len(e)}; the largest miss is {max(own) / m:.0%} of the average quarter, the next {sorted(own)[-2] / m:.0%}")
near = [sum(abs(r["simple"][k] - r["a"]) < o for k in r["simple"] if r["simple"][k] is not None) for r, o in zip(C, own)]; print("quarters in which none of the simple forecasts was nearer than ours:", sum(x == 0 for x in near), "of", len(C))
U = [r for r in z.cases(unproven=True) if z.out23(r["q"])]
for me, res in z.compare(U).items():
    w = res[0][3]; print(f"with January to March 2024 ({me}): won {w} of {len(U)}; a twelfth quarter, if won, makes {w + 1} of 12 = {(w + 1) / 12:.0%} against the same rival (bar 70%)")
for me, res in z.compare(C).items(): print(f"proven quarters only ({me}): won {res[0][3]} of {len(C)}")
