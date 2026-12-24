"""Scores the forecasts fixed in frozen_choices.json. Reads revenue.csv, volumes.csv, prices.csv, ../c_vibra/revenue.csv. Nothing is fitted."""
import csv, datetime as dt
import pandas as pd
P5 = ["petrol", "ethanol", "diesel", "fuel_oil", "jet"]; P4 = P5[:4]
SEEN = ["2025Q3", "2026Q1", "2026Q2", "2026Q3"]; WARNED = ["2025Q4", "2026Q1"]
RIV_V = ["last_quarter", "year_ago", "year_ago_growth", "diesel_price", "last_volume_new_price"]   # the Vibra study's list
RIV = RIV_V + ["national_litres_price"]
SIDE = ["a_volume_only", "b_year_ago_ratio", "c_vibra_litres"]
def q_add(q, n): y, k = int(q[:4]), int(q[5]); i = y * 4 + k - 1 + n; return f"{i // 4}Q{i % 4 + 1}"
def months(q): y, k = int(q[:4]), int(q[5]); return [y * 100 + m for m in range(3 * k - 2, 3 * k + 1)]
def load():
    rev = {r["period"]: r for r in csv.DictReader(open("revenue.csv", encoding="utf-8"))}
    v = pd.read_csv("volumes.csv"); pr = pd.read_csv("prices.csv", index_col=0)
    return rev, {k: v.pivot(index="month", columns="product", values=k) for k in ("ipiranga", "vibra", "market")}, pr
def price(pr, q): d = pr.reindex(months(q)); return d.fillna(d.mean())
def base(vol, pr, q, prods=P4, last=3, cut=0.0):
    p = price(pr, q)[prods].copy()
    for c in ("petrol", "ethanol", "diesel"):
        if c in prods: p[c] = p[c] - cut
    return float((vol.reindex(months(q))[prods] * p).iloc[:last].sum().sum())
def volume(vol, q): return float(vol.reindex(months(q))[P4].sum().sum())
def forecast(q, R, V, pr, **k):
    own, l, y, ly = V["ipiranga"], q_add(q, -1), q_add(q, -4), q_add(q, -5); r = R.get; f = {}
    if not r(l): return None
    rb = lambda vol, a, b, **kk: base(vol, pr, a, **kk) / base(vol, pr, b, **kk)
    f["FORMULA"] = r(l) * rb(own, q, l, **k)
    f["a_volume_only"] = r(l) * volume(own, q) / volume(own, l)
    f["c_vibra_litres"] = r(l) * rb(V["vibra"], q, l)
    f["national_litres_price"] = r(l) * rb(V["market"], q, l)
    f["last_quarter"] = r(l)
    dp = lambda z: price(pr, z)["diesel"].mean()
    f["diesel_price"] = r(l) * dp(q) / dp(l)
    vl = own.reindex(months(l))[P4].sum()
    f["last_volume_new_price"] = r(l) * (vl * price(pr, q)[P4].mean()).sum() / (vl * price(pr, l)[P4].mean()).sum()
    if r(y): f["year_ago"] = r(y)
    if r(y) and r(ly):
        f["year_ago_growth"] = r(y) * r(l) / r(ly)
        f["b_year_ago_ratio"] = r(y) * rb(own, q, y) * (r(l) / r(ly)) / rb(own, l, ly)
    return f
mean = lambda rows, k: sum(abs(r["e"][k]) for r in rows) / len(rows)
won = lambda rows, a, b: sum(abs(r["e"][a]) < abs(r["e"][b]) for r in rows)
def line(rows, name, who="FORMULA", riv=RIV, hard=None):
    rows = [r for r in rows if all(k in r["e"] for k in RIV + [who])]
    if not rows: print(f"{name}: no quarters"); return None
    h = hard or min(riv, key=lambda k: mean(rows, k)); w = won(rows, who, h)
    print(f"{name}: {who} v {h}: won {w} of {len(rows)} ({100 * w / len(rows):.0f}%), miss {mean(rows, who):.2f} v {mean(rows, h):.2f}"); return h
def build(rev, V, pr, R=None, **k):
    R = R or {q: float(r["value"]) for q, r in rev.items()}; rows = []; q = "2021Q2"
    while q <= "2026Q3":
        if q in rev and rev[q]["kind"] == "first":
            f = forecast(q, R, V, pr, **k)
            if f:
                m = months(q)[2]; y, mo = (m // 100, m % 100 + 1) if m % 100 < 12 else (m // 100 + 1, 1)
                a = float(rev[q]["value"]); lead = (dt.date.fromisoformat(rev[q]["release_date"]) - dt.date(y, mo, 25)).days
                rows.append({"q": q, "actual": a, "f": f, "lead": lead, "date": rev[q]["release_date"], "e": {z: 100 * (x / a - 1) for z, x in f.items()}})
        q = q_add(q, 1)
    return rows
def corr(a, b): return pd.Series(a).corr(pd.Series(b))
def main():
    rev, V, pr = load(); rows = build(rev, V, pr); cols = ["FORMULA"] + RIV + SIDE
    A = [r for r in rows if r["q"] >= "2024Q1"]; C = [r for r in rows if r["q"] < "2024Q1"]
    print("miss in % of the reported figure, + = forecast too high"); print("quarter  reported  released    lead " + " ".join(f"{c[:15]:>15}" for c in cols))
    for r in rows: print(f"{r['q']} {r['actual']:9.0f}  {r['date']} {r['lead']:4d} " + " ".join(f"{r['e'][c]:15.2f}" if c in r["e"] else f"{'-':>15}" for c in cols))
    print("\n== counted quarters and the sets fixed beforehand (hardest rival picked again on each set)")
    for n, s in [("A counted, 1Q24-3Q26", A), ("last 8", A[-8:]), ("A without figures seen before", [r for r in A if r["q"] not in SEEN]),
                 ("A without the two quarters under the regulator's warning", [r for r in A if r["q"] not in WARNED]), ("C 2021-2023, information only", C), ("all", rows)]:
        h = line(s, n); line(s, "   with the Vibra study's rivals only", riv=RIV_V)
        t = [r for r in s if all(k in r["e"] for k in RIV)]; print("   average miss: " + ", ".join(f"{c} {mean([r for r in t if c in r['e']], c):.2f}" for c in cols))
        if s is A: hA = h
    print(); line(A[-8:], "last 8 against the rival picked on A", hard=hA)
    print("\n== each rival on A"); [line(A, "A", hard=k) for k in RIV]
    print("\n== side versions on A"); [line(A, "A", who=s, hard=hA) for s in SIDE]
    for s in ("a_volume_only", "c_vibra_litres"): print(f"formula against {s} directly: won {won(A, 'FORMULA', s)} of {len(A)}")
    print("direction against last quarter right:", sum((r["f"]["FORMULA"] > r["f"]["last_quarter"]) == (r["actual"] > r["f"]["last_quarter"]) for r in A), "of", len(A),
          "| mean signed miss", round(sum(r["e"]["FORMULA"] for r in A) / len(A), 2), "| lead days", min(r["lead"] for r in A), "to", max(r["lead"] for r in A))
    print("\n== robustness fixed beforehand, on A")
    for n, k in [("last month of both quarters missing", {"last": 2}), ("fuel oil left out", {"prods": P4[:3]}), ("pump prices less R$0.60 a litre", {"cut": 0.6})]:
        line([r for r in build(rev, V, pr, **k) if r["q"] >= "2024Q1"], n)
    if rev["2023Q4"].get("reprinted"):
        R = {q: float(r["value"]) for q, r in rev.items()}; R["2023Q4"] = float(rev["2023Q4"]["reprinted"]); line([r for r in build(rev, V, pr, R) if r["q"] >= "2024Q1"], "4Q23 as printed again in 1Q24 (loyalty app moved into Ipiranga)")
    for r in A: line([x for x in A if x is not r], "without " + r["q"])
    print("\n== separate evidence from Vibra?")
    vr = {r["period"]: float(r["value"]) for r in csv.DictReader(open("../c_vibra/revenue.csv", encoding="utf-8"))}
    ve = {q: 100 * (vr[q_add(q, -1)] * base(V["vibra"], pr, q, P5) / base(V["vibra"], pr, q_add(q, -1), P5) / vr[q] - 1) for q in [r["q"] for r in A]}
    vg = [vr[r["q"]] / vr[q_add(r["q"], -1)] - 1 for r in A]; ig = [r["actual"] / r["f"]["last_quarter"] - 1 for r in A]
    print("Vibra's formula misses rebuilt:", {k: round(x, 2) for k, x in ve.items()})
    print(f"correlation over {len(A)} quarters: revenue growth of the two {corr(vg, ig):.2f}; formula misses {corr(list(ve.values()), [r['e']['FORMULA'] for r in A]):.2f}; signed 'last quarter' misses {corr([-x for x in vg], [r['e']['last_quarter'] for r in A]):.2f}")
    return rows
if __name__ == "__main__": main()
