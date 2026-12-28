"""After the first score. Rebuilds every forecast with separate code, splits our miss into revenue and margin, and tries harder judges. Prints no figures of the firms."""
import csv, datetime as dt, pathlib, statistics as st, itertools
H = pathlib.Path(__file__).resolve().parent; day = dt.date.fromisoformat
L = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))
m = {(r["company"], r["quarter"]): r for r in L("money.csv")}; cn = L("counts.csv"); fc = L("forecasts.csv")
def prev(q, k=1):
    y, n = int(q[:4]), int(q[-1])
    for _ in range(k): y, n = (y - 1, 4) if n == 1 else (y, n - 1)
    return f"{y}Q{n}"
def rebuild(c, q):
    res = day(m[(c, q)]["results_date"])
    v = [r for r in cn if r["company"] == c and r["quarter"] == q and r["kind"] == "notice" and (res - day(r["printed"])).days >= 5]
    if not v: return None
    z = max(v, key=lambda r: r["printed"]); on = day(z["printed"]); k = prev(q)
    while (c, k) in m and day(m[(c, k)]["results_date"]) >= on: k = prev(k)
    base = [prev(k, j) for j in range(4)]; g = r_ = f = 0
    for b in base:
        w = [r for r in cn if r["company"] == c and r["quarter"] == b and day(r["printed"]) <= on]
        if (c, b) not in m or not w: return None
        g += float(m[(c, b)]["gross"]); r_ += float(m[(c, b)]["revenue"]); f += float(max(w, key=lambda r: (r["printed"], float(r["flats"])))["flats"])
    return float(z["flats"]) * g / f, float(z["flats"]) * r_ / f, g / r_, (res - on).days
bad = 0; R = []
for r in fc:
    x = rebuild(r["company"], r["quarter"]); a = float(r["actual"]); bad += x is None or abs(x[0] - float(r["ours"])) > .002
    if r["counted"] == "True": R.append(dict(r, a=a, o=float(r["ours"]), rev=x[1], mg=x[2], lead=x[3], ar=float(m[(r["company"], r["quarter"])]["revenue"])))
n_all = sum(rebuild(c, q) is not None for c, q in m)
print(f"forecasts rebuilt with separate code: {len(fc)}, different: {bad}; forecasts possible by the separate code: {n_all}")
def corr(x, y): return st.correlation(x, y)
for c in ("lokum", "atal", "archicom"):
    z = [r for r in R if r["company"] == c]; s = st.mean(r["a"] for r in z); sr = st.mean(r["ar"] for r in z)
    e = lambda f: st.mean(abs(f(r) - r["a"]) for r in z) / s
    print(f"\n{c}: our miss {e(lambda r: r['o']):.1%}; with the true revenue and our margin {e(lambda r: r['ar'] * r['mg']):.1%}; with our revenue and the true margin {e(lambda r: r['rev'] * r['a'] / r['ar']):.1%}; our revenue forecast alone misses revenue by {st.mean(abs(r['rev'] - r['ar']) for r in z) / sr:.1%}")
    print(f"   leaning: ours less reported, average {st.mean(r['o'] - r['a'] for r in z) / s:+.1%}; within 10% of the figure {sum(abs(r['o'] / r['a'] - 1) <= .1 for r in z)}, within 20% {sum(abs(r['o'] / r['a'] - 1) <= .2 for r in z)} of {len(z)}")
    print(f"   ups and downs explained (squared correlation): ours {corr([r['o'] for r in z], [r['a'] for r in z]) ** 2:.0%}, average of last 4 {corr([float(r['average of last 4']) for r in z if r['average of last 4'] not in ('', 'False')], [r['a'] for r in z if r['average of last 4'] not in ('', 'False')]) ** 2:.0%}; reported profit against reported revenue {corr([r['ar'] for r in z], [r['a'] for r in z]) ** 2:.0%}")
    print("   three worst:", "; ".join(f"{r['quarter']} {r['o'] / r['a'] - 1:+.0%} of the quarter ({(r['o'] - r['a']) / s:+.0%} of the average quarter)" for r in sorted(z, key=lambda r: -abs(r["o"] - r["a"]))[:3]))
    print(f"   direction: right side of the average of last 4 in {sum((r['o'] > float(r['average of last 4'])) == (r['a'] > float(r['average of last 4'])) for r in z if r['average of last 4'] not in ('', 'False'))} of {len(z)}; margin moved from its last-4 value by a middle {st.median(abs(r['a'] / r['ar'] - r['mg']) for r in z) * 100:.1f} points")
