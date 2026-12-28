"""Scores the frozen formulas (frozen_choices.json). Inputs: stock.csv, cost.csv, extras.csv, guided_gap.csv; counts, dates and outlook from the sister study."""
import csv, datetime as dt, importlib.util, pathlib, statistics as st
H = pathlib.Path(__file__).resolve().parent; T = H.parent / "c_tesla_revenue"
D = dt.date.fromisoformat
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
sp = importlib.util.spec_from_file_location("sister", T / "score.py"); sis = importlib.util.module_from_spec(sp); sp.loader.exec_module(sis)
QS, back = sis.QS, sis.back
CAND = [q for q in QS if "2016Q2" <= q <= "2019Q4" or "2024Q1" <= q <= "2026Q3"]
ODD = ("2016Q4", "2018Q1"); SEEN = [q for q in CAND if q >= "2024"]
sig = {r["quarter"]: r for r in rd(T / "signals.csv")}
for r in rd(H / "extras.csv"):                              # cars made before the notices printed them: quarter, production, prod_sx
    sig[r["quarter"]].update({k: r[k] for k in ("production", "prod_sx") if r[k]})
num = lambda q, k: float(sig[q][k]) if q in sig and sig[q].get(k) not in (None, "") else None
rel = {r["quarter"]: D(r["first_release"]) for r in rd(T / "dates.csv")}
prints = {}
for r in rd(H / "stock.csv"): prints.setdefault(r["quarter"], []).append((D(r["print_date"]), float(r["value"])))
for v in prints.values(): v.sort()
cost = {r["quarter"]: float(r["auto_cost"]) for r in rd(H / "cost.csv")}
dos = {r["quarter"]: float(r["days_of_supply"]) for r in rd(H / "cost.csv") if r["days_of_supply"]}
ggap = {r["quarter"]: float(r["gap"]) for r in rd(H / "guided_gap.csv") if r["gap"]}
actual = lambda q: prints[q][0][1]
cutoff = lambda q: rel[q] - dt.timedelta(days=5)
def S(q, a):
    p = [v for d, v in prints.get(q, []) if d <= a]; return p[-1] if p else None
def gap(q):
    p, d = num(q, "production"), num(q, "deliveries"); return None if p is None or d is None else p - d
def cpc(q): return cost[q] / num(q, "deliveries")
def main_f(q, a): return S(back(q, 1), a) + gap(q) * cpc(back(q, 1))

def forecasts(q):
    a = cutoff(q); assert D(sig[q]["notice_date"]) <= a, "notice late"
    r = {n: S(back(q, n), a) for n in range(1, 10)}; p = back(q, 1); c = cpc(p); L = r[1]
    m = main_f(q, a); av = lambda n: sum(r[i] for i in range(1, n + 1)) / n; N = (3, 4, 6, 8)
    p4 = [back(q, i) for i in range(1, 5)]
    s1 = L + gap(q) * sum(cost[x] for x in p4) / sum(num(x, "deliveries") for x in p4)
    w = lambda k, s, x: num(x, k) + num(x, s)
    s2 = L + (w("production", "prod_sx", q) - w("deliveries", "sx", q)) * cost[p] / w("deliveries", "sx", p)
    left = []
    for x in p4:
        if gap(x) is not None and back(x, 1) in cost: left.append(S(x, a) - S(back(x, 1), a) - gap(x) * cpc(back(x, 1)))
    s3 = m + (st.mean(left) if left else 0)
    F = {"MAIN": m, "S1": s1, "S2": s2, "S3": s3}
    A = {"A01 last quarter": L, "A02 year ago": r[4], "A03 half last, half year ago": (L + r[4]) / 2, "A04 year ago x growth": r[4] * L / r[5]}
    for i, n in enumerate(N): A[f"A{5+i:02d} average {n}"] = av(n)
    sea = L + r[4] - r[5]; A["A09 last + season"] = sea; A["A10 last x season"] = L * r[4] / r[5]
    A["A11 last + season, 2 years"] = L + (r[4] - r[5] + r[8] - r[9]) / 2; A["A12 last x season, 2 years"] = L * (r[4] / r[5] + r[8] / r[9]) / 2
    A["A13 trend"] = L + (L - r[5]) / 4; A["A14 run on"] = 2 * L - r[2]
    for i, n in enumerate(N):
        A[f"A{15+i} half year ago, half average {n}"] = (r[4] + av(n)) / 2; A[f"A{19+i} half last, half average {n}"] = (L + av(n)) / 2
        A[f"A{23+i} half season, half average {n}"] = (sea + av(n)) / 2
    A["A27 half season, half last"] = (sea + L) / 2; A["A28 half A04, half last"] = (A["A04 year ago x growth"] + L) / 2
    g1, g4 = gap(p), gap(back(q, 4))
    A["A29 gap reverses"] = L - (g1 or 0) * c; A["A30 half the gap reverses"] = L - (g1 or 0) * c / 2
    A["A31 season in cars"] = L + (g4 or 0) * c
    for k, mode in (("A32 delivery outlook, season", "season"), ("A33 delivery outlook, even", "even")):
        o = sis.outlook(q, mode); o = 104800 if q == "2019Q4" else (o[0] if o else None)
        A[k] = L * o / num(p, "deliveries") if o else L
    for i, n in enumerate(N): A[f"A{34+i} half outlook, half average {n}"] = (A["A32 delivery outlook, season"] + av(n)) / 2
    g = ggap.get(q)
    for k, fb in (("A38 guided gap, else last", L), ("A39 guided gap, else season", sea), ("A40 guided gap, else average 4", av(4))): A[k] = L + g * c if g is not None else fb
    for i, n in enumerate(N): A[f"A{43+i} half guided gap, half average {n}"] = (A["A38 guided gap, else last"] + av(n)) / 2
    A["A41 days of supply back to usual"] = L * st.mean(dos[x] for x in p4) / dos[p] if all(x in dos for x in p4) else L
    A["A42 half A41, half average 4"] = (A["A41 days of supply back to usual"] + av(4)) / 2
    rev = float([x for x in rd(T / "prints.csv") if x["line"] == "automotive" and x["quarter"] == p][0]["value"])
    B = {"B1 last x deliveries": L * num(q, "deliveries") / num(p, "deliveries"), "B2 last x cars made": L * num(q, "production") / num(p, "production") if num(p, "production") else L,
         "B3 half the step": (m + L) / 2, "B4 revenue per car": L + gap(q) * rev / num(p, "deliveries"), "B5 cost of 4 quarters": s1, "B6 S and X double": s2,
         "B7 with drift": s3, "B8 half main, half average 4": (m + av(4)) / 2, "B9 half main, half season": (m + sea) / 2}
    return F, A, B

def verdict(n, w, l8, m, h):
    if n < 12: return "too few quarters to judge"
    full = lambda w, l8: w / n >= .7 and l8 >= 5 and m < h
    if full(w, l8): return "worth building" if full(w - 1, l8 - 1) else "build with caution (one flipped win breaks it)"
    return "build with caution" if m <= .9 * h and w / n >= .5 else "skip"

def table(qs, name, X, ours="MAIN", show=0):
    lev = st.mean(actual(q) for q in qs)
    for how in "PL":
        miss = lambda g, k, q: abs(X[q][g][k] - actual(q)) / (actual(q) if how == "P" else lev)
        mean = lambda g, k, s=qs: st.mean(miss(g, k, q) for q in s)
        m = mean(0, ours); print(f"== {name} | {ours} | measured {how} | n={len(qs)} | our miss {m:.2%}")
        for g, nm in ((1, "A"), (2, "B")):
            rk = sorted(X[qs[0]][g], key=lambda k: mean(g, k)); h = rk[0]; wins = [miss(0, ours, q) < miss(g, h, q) for q in qs]
            print(f"   {nm}: hardest {h} {mean(g, h):.2%} | won {sum(wins)}/{len(qs)} | last 8: {sum(wins[-8:])}, {mean(0, ours, qs[-8:]):.2%} v {mean(g, h, qs[-8:]):.2%} | {verdict(len(qs), sum(wins), sum(wins[-8:]), m, mean(g, h))} | one win flipped: {verdict(len(qs), sum(wins)-1, sum(wins[-8:])-1, m, mean(g, h))}")
            for k in rk[:show]: print(f"        {k:36s}{mean(g, k):8.2%}  we win {sum(miss(0, ours, q) < miss(g, k, q) for q in qs)}")
    return min(X[qs[0]][1], key=lambda k: st.mean(abs(X[q][1][k] - actual(q)) / actual(q) for q in qs))

if __name__ == "__main__":
    X, bad = {}, []
    for q in CAND:
        try: X[q] = forecasts(q); actual(q)
        except Exception as e: X.pop(q, None); bad.append((q, repr(e)))
    print("not scored:", bad); qs = [q for q in CAND if q in X]
    hard = table(qs, "COUNTED", X, show=60)
    for s in ("S1", "S2", "S3"): table(qs, "counted", X, s)
    for nm, sub in (("not seen before the freeze (2016Q2-2019Q4)", [q for q in qs if q not in SEEN]), ("2024 on (seen)", [q for q in qs if q in SEEN]), ("from 2018Q1", [q for q in qs if q >= "2018"]),
                    ("without 2016Q4 and 2018Q1", [q for q in qs if q not in ODD]), *((f"without {o}", [q for q in qs if q != o]) for o in ODD)): table(sub, nm, X)
    print("\nquarter  lead to print, to release | actual  main  " + hard + " | misses")
    for q in qs:
        a, m, h = actual(q), X[q][0]["MAIN"], X[q][1][hard]; n = D(sig[q]["notice_date"])
        print(q, (prints[q][0][0] - n).days, (rel[q] - n).days, "|", f"{a:.0f} {m:.0f} {h:.0f} | {m/a-1:+.1%} {h/a-1:+.1%}", "WON" if abs(m - a) < abs(h - a) else "")
    print("\none quarter left out:")
    for how in "PL":
        for q in qs:
            s = [x for x in qs if x != q]; l = st.mean(actual(x) for x in s); mm = lambda g, k: st.mean(abs(X[x][g][k] - actual(x)) / (actual(x) if how == "P" else l) for x in s)
            h = min(X[s[0]][1], key=lambda k: mm(1, k)); w = [abs(X[x][0]["MAIN"] - actual(x)) < abs(X[x][1][h] - actual(x)) for x in s]
            print(f"  {how} without {q}: {sum(w)}/{len(s)}, last 8 {sum(w[-8:])}, {mm(0, 'MAIN'):.2%} v {mm(1, h):.2%} {h} | {verdict(len(s), sum(w), sum(w[-8:]), mm(0, 'MAIN'), mm(1, h))}")
