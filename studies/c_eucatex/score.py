"""Scores the frozen forecasts. Reads data/revenue.csv (local), customs.csv, dollar.csv. Prints totals only; --detail prints each quarter (local use)."""
import csv, math, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
def rows(f): return list(csv.DictReader(open(H / f, encoding="utf-8")))
qs = [f"{y}Q{q}" for y in range(2014, 2028) for q in range(1, 5)]
def back(q, n): return qs[qs.index(q) - n]
CU = {r["month"]: {k: float(v) for k, v in r.items() if k != "month"} for r in rows("customs.csv")}
FX = {r["month"]: float(r["reais_per_dollar"]) for r in rows("dollar.csv")}
OWN = next((a[4:] for a in sys.argv if a.startswith("own=")), "2018-10")   # first month after the plant swap (amendment 1; frozen: 2018-09)
def months(q, lag=0):
    a = int(q[:4]) * 12 + 3 * int(q[5]) - 3 - lag
    return [f"{(a + i) // 12}-{(a + i) % 12 + 1:02d}" for i in range(3)]
def X(q): return sum(FX[m] for m in months(q)) / 3
def V(q, use="own", unit="usd", rate=True, lag=0):
    t = 0
    for m in months(q, lag):
        c = CU[m]
        v = {"own": c["salto_" + unit] + (c["botucatu_" + unit] if m >= OWN else 0), "salto": c["salto_" + unit],
             "both": c["salto_" + unit] + c["botucatu_" + unit], "brazil": c["brazil_" + unit]}[use]
        t += v * (FX[m] if rate else 1)
    return t
def gm(x): return math.exp(sum(map(math.log, x)) / len(x)) if x else None
def forecasts(q, R):
    p, y, z = back(q, 1), back(q, 4), back(q, 5); L, Y = R[p], R[y]
    fy, fl = X(q) / X(y), X(q) / X(p)
    g = L / R[z] if z in R else X(p) / X(z)            # latest yearly growth; where the older base is not to hand, the dollar's own change
    gd = g / (X(p) / X(z))                             # the same with the dollar taken out
    def av(n):
        k = [back(q, i) for i in range(1, n + 1) if back(q, i) in R]
        return sum(R[i] for i in k) / len(k), sum(R[i] / X(i) for i in k) / len(k) * X(q)
    st = gm([R[back(q, k)] / R[back(q, k + 1)] for k in (4, 8, 12) if back(q, k) in R and back(q, k + 1) in R]) or 1
    sd = gm([R[back(q, k)] / X(back(q, k)) / (R[back(q, k + 1)] / X(back(q, k + 1))) for k in (4, 8, 12) if back(q, k) in R and back(q, k + 1) in R]) or 1
    y2 = back(q, 8); two = (Y + R[y2]) / 2 if y2 in R else Y; twod = (Y / X(y) + R[y2] / X(y2)) / 2 * X(q) if y2 in R else Y * fy
    lq = L / R[back(q, 2)] if back(q, 2) in R else 1
    A = {"A1 year ago": Y, "A2 year ago x dollar": Y * fy, "A3 year ago x latest growth": Y * g, "A4 year ago x dollar x latest growth without dollar": Y * fy * gd,
         "A5 year ago x half latest growth": Y * (1 + g) / 2, "A6 year ago x dollar x half latest growth without dollar": Y * fy * (1 + gd) / 2,
         "A7 last quarter": L, "A8 last quarter x dollar": L * fl, "A9 last quarter x latest quarterly change": L * lq,
         "A10 last quarter x usual season": L * st, "A11 last quarter x dollar x usual season": L * fl * sd,
         "A12 same quarter, two-year average": two, "A13 A12 with dollar": twod}
    n = 14
    for k in (3, 4, 6):
        a, b = av(k); A[f"A{n} average of last {k}"] = a; A[f"A{n+1} average of last {k} with dollar"] = b; A[f"A{n+2} average of last {k} x latest growth"] = a * g; n += 3
    a4 = av(4)[1]; a3 = av(3)[1]; a6 = av(6)[1]
    A["A23 half year ago, half last"] = (Y + L) / 2; A["A24 half A2, half A8"] = (Y * fy + L * fl) / 2; A["A25 half A2, half average of 4 with dollar"] = (Y * fy + a4) / 2
    A["A26 average of A2, A8, average of 4 with dollar"] = (Y * fy + L * fl + a4) / 3; A["A27 half A3, half A8"] = (Y * g + L * fl) / 2
    A["A28 half A4, half A8"] = (Y * fy * gd + L * fl) / 2; A["A29 half A8, half average of 6 with dollar"] = (L * fl + a6) / 2
    A["A30 tariff rule on A2"] = L * fl if "2025Q3" <= q <= "2026Q2" else Y * fy
    A["A31 tariff rule on A24"] = L * fl if "2025Q3" <= q <= "2026Q2" else (Y * fy + L * fl) / 2
    A["A32 tariff rule on average of 4 with dollar"] = L * fl if "2025Q3" <= q <= "2026Q2" else a4
    gy = lambda **k: V(q, **k) / V(y, **k); gl = lambda **k: V(q, **k) / V(p, **k)
    W = {"W1 year ago x whole-Brazil fibreboard growth": Y * gy(use="brazil"), "W2 last quarter x whole-Brazil fibreboard change": L * gl(use="brazil")}
    W["W3 average of W1, W2"] = sum(W.values()) / 2
    main = Y * gy()
    B = {"B1 without the exchange rate": Y * gy(rate=False), "B2 Salto only": Y * gy(use="salto"), "B3 both towns throughout": Y * gy(use="both"), "B4 last quarter x change in customs value": L * gl(),
         "B5 average of main and A2": (main + Y * fy) / 2, "B6 average of main and A8": (main + L * fl) / 2, "B7 kilos x dollar": Y * gy(unit="kg", rate=False) * fy, "B8 average of main and B4": (main + L * gl()) / 2}
    S = {"S1 window two months earlier": Y * gy(lag=2), "S2 year ago plus change in customs value": Y + (V(q) - V(y)) / 1000}
    return main, A, W, B, S
def main():
    R = {r["quarter"]: float(r["export_kbrl"]) for r in rows("data/revenue_asprinted.csv" if "asprinted" in sys.argv else "data/revenue.csv")}
    al = [q for q in qs if q in R and "2018Q1" <= q <= "2026Q3" and back(q, 1) in R and back(q, 4) in R]
    Q0 = [q for q in al if not "2020" <= q[:4] <= "2023"]; T = {}
    for q in al:
        m, A, W, B, S = forecasts(q, R); T[q] = {"act": R[q], "main": m, **A, **W, **B, **S}
    names = lambda c: [k for k in T[Q0[0]] if k[0] == c and k[1].isdigit()]
    miss = lambda q, k: abs(T[q][k] / T[q]["act"] - 1) * 100
    avg = lambda Q, k: sum(miss(q, k) for q in Q) / len(Q) if Q else float("nan")
    wins = lambda Q, k: sum(miss(q, "main") < miss(q, k) for q in Q)
    print("scored", len(al), "| counted", len(Q0), Q0[0], "to", Q0[-1])
    def verdict(w, n, l8, a, b):
        if n < 12: return "too few quarters"
        if w / n >= .7 and l8 >= 5 and a < b: return "worth building"
        return "build with caution" if a <= .9 * b and w / n >= .5 else "skip"
    def judge(Q, k): return verdict(wins(Q, k), len(Q), wins(Q[-8:], k), avg(Q, "main"), avg(Q, k))
    seen = ("2025Q1", "2026Q1")
    def cuts(k):
        for n, Q in {"counted": Q0, "last 8": Q0[-8:], "2018 and 2019": [q for q in Q0 if q < "2020"], "2024 on": [q for q in Q0 if q > "2023Z"],
                     "2019 and 2024 on (full history)": [q for q in Q0 if q >= "2019"], "without quarters scouts saw": [q for q in Q0 if q not in seen],
                     "without four quarters touched by the swap": [q for q in Q0 if not "2018Q3" <= q <= "2019Q2"], "without tariff year": [q for q in Q0 if not "2025Q3" <= q <= "2026Q2"]}.items():
            f = lambda k: "     -" if 0 < len(Q0) - len(Q) < 5 and "--detail" not in sys.argv else f"{avg(Q, k):6.1f}"     # added after the first score: averages that would give away a few quarters are not printed
            print(f"   {n:42s} n={len(Q):2d}  ours {f('main')}  rival {f(k)}  won {wins(Q, k):2d}  {judge(Q, k)}")
        w, l8 = wins(Q0, k), wins(Q0[-8:], k)
        rem = [judge([x for x in Q0 if x != q], k) for q in Q0]
        print("   VERDICT:", judge(Q0, k), "| one win flipped:", verdict(w - 1, len(Q0), max(0, l8 - 1), avg(Q0, "main"), avg(Q0, k)), "| single quarters whose removal changes it:", sum(v != judge(Q0, k) for v in rem))
    hard = None
    for t, c in (("GRADE A, no customs count", "A"), ("GRADE A with whole-Brazil exports as a rival too", "AW"), ("GRADE B, shorter forms", "B")):
        o = sorted((k for x in c for k in names(x)), key=lambda k: avg(Q0, k)); print("\n" + t)
        for k in o: print(f"   {k:58s} miss {avg(Q0, k):6.1f}   last 8 {avg(Q0[-8:], k):6.1f}   ours closer {wins(Q0, k)} of {len(Q0)}")
        print("  hardest:", o[0]); cuts(o[0]); hard = hard or o[0]
    print("\nSide versions, shorter forms and whole-Brazil forms against", hard)
    for k in names("S") + names("B") + names("W"): print(f"   {k:58s} miss {avg(Q0, k):6.1f}  closer than rival {sum(miss(q, k) < miss(q, hard) for q in Q0)}  last 8: {sum(miss(q, k) < miss(q, hard) for q in Q0[-8:])}")
    if "--detail" in sys.argv:
        for q in al: print(q, round(T[q]["act"]), *(f"{(T[q][k] / T[q]['act'] - 1) * 100:+.1f}" for k in ("main", hard, "A2 year ago x dollar", "S1 window two months earlier", "S2 year ago plus change in customs value")))
if __name__ == "__main__": main()
