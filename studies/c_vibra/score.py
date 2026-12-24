"""Scores the forecasts fixed in frozen_choices.json. Reads revenue.csv, volumes.csv, prices.csv. Nothing is fitted."""
import csv, datetime as dt, sys
import pandas as pd
P5 = ["petrol", "ethanol", "diesel", "fuel_oil", "jet"]
def q_add(q, n): y, k = int(q[:4]), int(q[5]); i = y * 4 + k - 1 + n; return f"{i // 4}Q{i % 4 + 1}"
def months(q): y, k = int(q[:4]), int(q[5]); return [y * 100 + m for m in range(3 * k - 2, 3 * k + 1)]
def load():
    rev = {r["period"]: r for r in csv.DictReader(open("revenue.csv", encoding="utf-8"))}
    v = pd.read_csv("volumes.csv"); pr = pd.read_csv("prices.csv", index_col=0)
    return rev, v.pivot(index="month", columns="product", values="vibra"), v.pivot(index="month", columns="product", values="market"), pr
def price(pr, q):
    d = pr.reindex(months(q)); return d.fillna(d.mean())
def base(vol, pr, q, prods=P5, last=3, cut=0.0):
    p = price(pr, q)[prods].copy()
    for c in ("petrol", "ethanol", "diesel"): p[c] = p[c] - cut
    return float((vol.reindex(months(q))[prods] * p).iloc[:last].sum().sum())
def volume(vol, q): return float(vol.reindex(months(q))[P5].sum().sum())
def forecast(q, R, own, mkt, pr, **k):
    l, y, ly = q_add(q, -1), q_add(q, -4), q_add(q, -5); r = lambda z: R.get(z); f = {}
    if not r(l): return None
    b = {z: base(own, pr, z, **k) for z in (q, l)}
    f["FORMULA"] = r(l) * b[q] / b[l]
    f["a_volume_only"] = r(l) * volume(own, q) / volume(own, l)
    f["c_whole_market"] = r(l) * base(mkt, pr, q) / base(mkt, pr, l)
    f["last_quarter"] = r(l)
    dp = lambda z: price(pr, z)["diesel"].mean()
    f["diesel_price"] = r(l) * dp(q) / dp(l)
    vl = own.reindex(months(l))[P5].sum()
    f["last_volume_new_price"] = r(l) * (vl * price(pr, q)[P5].mean()).sum() / (vl * price(pr, l)[P5].mean()).sum()
    if r(y): f["year_ago"] = r(y)
    if r(y) and r(ly): f["year_ago_growth"] = r(y) * r(l) / r(ly)
    if r(y) and r(ly) and months(ly)[0] >= 201801:
        f["b_year_ago_ratio"] = r(y) * base(own, pr, q) / base(own, pr, y) * (r(l) / r(ly)) / (base(own, pr, l) / base(own, pr, ly))
    return f
RIV = ["last_quarter", "year_ago", "year_ago_growth", "diesel_price", "last_volume_new_price"]
def summary(rows, name, hard=None, who="FORMULA"):
    rows = [r for r in rows if all(k in r["e"] for k in RIV + [who])]
    if not rows: print(name, "no quarters"); return None
    mean = lambda k: sum(abs(r["e"][k]) for r in rows) / len(rows)
    h = hard or min(RIV, key=mean); w = sum(abs(r["e"][who]) < abs(r["e"][h]) for r in rows)
    print(f"{name}: {who} v {h}: won {w} of {len(rows)} ({100 * w / len(rows):.0f}%), miss {mean(who):.2f} v {mean(h):.2f}")
    return h
def main():
    rev, own, mkt, pr = load(); R = {k: float(r["value"]) for k, r in rev.items()}
    rows = []; q = "2019Q1"
    while q <= "2026Q3":
        if q in R and rev[q]["kind"] == "first":
            f = forecast(q, R, own, mkt, pr)
            if f:
                m = months(q)[2]; y, mo = m // 100, m % 100 + 1; y, mo = (y + 1, 1) if mo == 13 else (y, mo)
                lead = (dt.date.fromisoformat(rev[q]["release_date"]) - dt.date(y, mo, 25)).days
                rows.append({"q": q, "actual": R[q], "f": f, "lead": lead, "e": {k: 100 * (x / R[q] - 1) for k, x in f.items()}, "date": rev[q]["release_date"]})
        q = q_add(q, 1)
    A = [r for r in rows if r["q"] >= "2024Q1"]; B = [r for r in rows if r["q"] < "2020Q1"]; C = [r for r in rows if "2020Q1" <= r["q"] < "2024Q1"]
    cols = ["FORMULA"] + RIV + ["a_volume_only", "b_year_ago_ratio", "c_whole_market"]
    print("miss in % of the reported figure, + = forecast too high"); print("quarter  reported  released    lead " + " ".join(f"{c[:15]:>15}" for c in cols))
    for r in rows: print(f"{r['q']} {r['actual']:9.0f}  {r['date']} {r['lead']:4d} " + " ".join(f"{r['e'][c]:15.2f}" if c in r["e"] else f"{'-':>15}" for c in cols))
    print()
    for n, s in [("A counted, 1Q24-3Q26", A), ("last 8", A[-8:]), ("B 2019, not shown in print", B), ("A+B outside 2020-2023", A + B), ("C 2020-2023, information", C), ("all", rows)]:
        h = summary(s, n)
        s2 = [r for r in s if all(k in r["e"] for k in RIV)]
        print("   average miss: " + ", ".join(f"{c} {sum(abs(r['e'][c]) for r in s2 if c in r['e']) / max(1, sum(c in r['e'] for r in s2)):.2f}" for c in cols))
        if n == "A counted, 1Q24-3Q26": hA = h
    print(); summary(A[-8:], "last 8 against the rival picked on set A", hA)
    for r_ in RIV: summary(A, "A", r_)
    for s in ("a_volume_only", "b_year_ago_ratio", "c_whole_market"): summary(A, "A side version", hA, s)
    print("mean signed miss on A", round(sum(r["e"]["FORMULA"] for r in A) / len(A), 2), "| lead days on A", min(r["lead"] for r in A), "to", max(r["lead"] for r in A))
    return rows
if __name__ == "__main__": main()
