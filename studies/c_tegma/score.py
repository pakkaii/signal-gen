"""Scores the frozen forecasts. Reads data/revenue.csv and data/market.csv (local), counts.csv, diesel.csv. Prints totals and who was closer.
score.py          verdict set (first prints);   score.py workbook   the workbook's figures alone;   --detail shows each quarter (local use only)"""
import csv, datetime as dt, math, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
SET = next((s for s in ("workbook", "asprinted") if s in sys.argv), "first")
def rows(f): return list(csv.DictReader(open(H / f, encoding="utf-8")))
qs = [f"{y}Q{q}" for y in range(2009, 2028) for q in range(1, 5)]
def back(q, n): return qs[qs.index(q) - n]
RV = {r["quarter"]: r for r in rows("data/revenue.csv")}
R = {q: float(r[SET] or r["workbook"]) for q, r in RV.items()}
G = {q: float(r["group_net"]) for q, r in RV.items() if r["group_net"]}
EST = {q: float(r["analysts_year"]) for q, r in RV.items() if r["analysts_year"]}
CM = {r["month"]: (float(r["cars"]), float(r["light_vans"]), float(r["exports"])) for r in rows("counts.csv")}
MK = {r["month"]: float(r["market"]) for r in rows("data/market.csv")}
DM = {r["month"]: float(r["price"]) for r in rows("diesel.csv")}
def months(q): return [f"{q[:4]}-{3 * int(q[5]) - 2 + i:02d}" for i in range(3)]
def C(q, use=(0, 1, 2)): return sum(CM[m][j] for m in months(q) for j in use)
def D(q):
    v = [DM[m] for m in months(q) if m in DM]
    return sum(v) / len(v) if v else None
def easter(y):
    a, b, c = y % 19, y // 100, y % 100; d, e = b // 4, b % 4; g = (8 * b + 13) // 25; h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451
    n = h + l - 7 * m + 114; return dt.date(y, n // 31, n % 31 + 1)
def holidays(y):
    e = easter(y); f = {(1, 1), (4, 21), (5, 1), (9, 7), (10, 12), (11, 2), (11, 15), (12, 25)} | ({(11, 20)} if y >= 2024 else set())
    return {dt.date(y, *x) for x in f} | {e + dt.timedelta(n) for n in (-48, -47, -2, 60)}
def W(q):
    n = 0
    for m in months(q):
        d = dt.date(int(m[:4]), int(m[5:]), 1); h = holidays(d.year)
        while d.month == int(m[5:]): n += d.weekday() < 5 and d not in h; d += dt.timedelta(1)
    return n
def gm(x): return math.exp(sum(map(math.log, x)) / len(x))
def steps(q, n, f=lambda z: R[z]): return gm([f(back(q, k)) / f(back(q, k + 1)) for k in range(4, 4 * n + 1, 4) if back(q, k + 1) in R])
def forecasts(q):
    p, y, z = back(q, 1), back(q, 4), back(q, 5); L, Y, g = R[p], R[y], R[p] / R[z]
    c = lambda u=(0, 1, 2): (C(q, u) / C(y, u), C(p, u) / C(z, u))
    cn, cl = c(); s3 = steps(q, 3); perday = lambda k: R[k] / W(k)
    d1 = (D(q) / D(p)) if D(q) and D(p) else 1; d2 = (D(y) / D(z)) if D(y) and D(z) else None
    n = [k for k in (1, 2, 3, 4) if back(q, k + 4) in R]
    A = {"A1 last quarter": L, "A2 year ago": Y, "A3 year ago x latest growth": Y * g, "A4 last quarter x usual season": L * s3, "A5 same, up to 5 years": L * steps(q, 5),
         "A6 half year ago, half last": (Y + L) / 2, "A7 average of last four": sum(R[back(q, k)] for k in (1, 2, 3, 4)) / 4,
         "A8 same quarter, two-year average": (Y + R[back(q, 8)]) / 2 if back(q, 8) in R else Y,
         "A9 year ago x four-quarter growth": Y * sum(R[back(q, k)] for k in n) / sum(R[back(q, k + 4)] for k in n), "A10 year ago x half latest growth": Y * (1 + g) / 2,
         "A11 A3 with working days": Y * g * (W(q) / W(y)) / (W(p) / W(z)), "A12 A4 with working days": L / W(p) * W(q) * steps(q, 3, perday),
         "A13 A3 with diesel": Y * g * ((d1 / d2) ** .35 if d2 else 1), "A14 A4 with diesel": L * s3 * d1 ** .35}
    A["A15 average of A3, A4"] = (A["A3 year ago x latest growth"] + L * s3) / 2; A["A16 average of A1, A3, A4"] = (L + Y * g + L * s3) / 3
    A["A17 average of A1, A4"] = (L + L * s3) / 2; A["A18 average of A4, A9"] = (L * s3 + A["A9 year ago x four-quarter growth"]) / 2
    A["A19 average of A11, A12"] = (A["A11 A3 with working days"] + A["A12 A4 with working days"]) / 2
    an = None
    if q in EST: an = (EST[q] - sum(G[back(q, k)] for k in (1, 2, 3))) * L / G[p]
    A["A20 A3, analysts in Q4"] = an or Y * g; A["A21 A4, analysts in Q4"] = an or L * s3
    main = Y * cn * g / cl; b3 = L * C(q) / C(p)
    a, b = c((0, 1)), c((0, 2))
    B = {"B1 cars only": Y * cn, "B2 revenue per car only": Y * g / cl, "B3 last quarter x change in cars": b3, "B4 main without exports": Y * g * a[0] / a[1],
         "B5 main without light vans": Y * g * b[0] / b[1], "B6 average of main and B3": (main + b3) / 2, "B7 half the growth per car": Y * cn * (1 + g / cl) / 2}
    r2 = R[back(q, 2)] / R[back(q, 6)] / (C(back(q, 2)) / C(back(q, 6))) if back(q, 6) in R else g / cl
    M = lambda k: sum(MK[m] for m in months(k))
    S = {"S1 growth per car over two quarters": Y * cn * (g / cl + r2) / 2, "S2 Tegma's own market table": Y * g * (M(q) / M(y)) / (M(p) / M(z))}
    return main, A, B, S, an, (cn, cl, g)
def main():
    T = {}
    for q in qs:
        if "2013Q2" <= q <= "2026Q3":
            m, A, B, S, an, x = forecasts(q); T[q] = {"act": R[q], "main": m, **A, **B, **S, "an": an, "x": x}
    names = lambda c: [k for k in next(iter(T.values())) if k[0] == c and k[1:2].isdigit()]
    miss = lambda q, k: abs(T[q][k] / T[q]["act"] - 1) * 100
    avg = lambda Q, k: sum(miss(q, k) for q in Q) / len(Q)
    wins = lambda Q, k: sum(miss(q, "main") < miss(q, k) for q in Q)
    al = list(T); Q0 = [q for q in al if not "2020" <= q[:4] <= "2023"]
    print("SET:", SET, "| scored", len(al), "counted", len(Q0), Q0[0], "to", Q0[-1])
    def verdict(w, n, l8, a, b):
        if n < 12: return "too few quarters"
        if w / n >= .7 and l8 >= 5 and a < b: return "worth building"
        return "build with caution" if a <= .9 * b and w / n >= .5 else "skip"
    seen = ("2024Q1", "2024Q3", "2024Q4", "2025Q1", "2025Q3", "2026Q2")
    def cuts(k):
        c = {"counted": Q0, "last 8": Q0[-8:], "all, 2020 to 2023 too": al, "2020 to 2023 only": [q for q in al if q not in Q0], "2013 to 2017 (not looked at before)": [q for q in Q0 if q < "2018"],
             "2018, 2019, 2024 on (the 19)": [q for q in Q0 if q >= "2018"], "2013 to 2019": [q for q in Q0 if q < "2020"], "2024 on": [q for q in Q0 if q > "2023Z"],
             "without quarters seen before": [q for q in Q0 if q not in seen],
             "without auto parts / auction breaks": [q for q in Q0 if not ("2014Q1" <= q <= "2014Q4" or "2016Q3" <= q <= "2017Q2")],
             "without strike quarters": [q for q in Q0 if q not in ("2018Q2", "2018Q3", "2019Q2", "2019Q3")]}
        for i in "1234": c[f"only Q{i}"] = [q for q in Q0 if q[5] == i]
        for n, Q in c.items(): print(f"   {n:38s} n={len(Q):2d}  ours {avg(Q, 'main'):6.2f}  rival {avg(Q, k):6.2f}  won {wins(Q, k)}")
        w = wins(Q0, k); l8 = wins(Q0[-8:], k); a, b = avg(Q0, "main"), avg(Q0, k); v = verdict(w, len(Q0), l8, a, b)
        def without(q): X = [x for x in Q0 if x != q]; return verdict(wins(X, k), len(X), wins(X[-8:], k), avg(X, "main"), avg(X, k))
        print("   VERDICT:", v, "| with one win flipped:", verdict(w - 1, len(Q0), max(0, l8 - 1), a, b), "| single quarters whose removal changes it:", [(q, without(q)) for q in Q0 if without(q) != v])
    for c, t in (("A", "GRADE A, no car counts"), ("B", "GRADE B, shorter forms")):
        print("\n" + t); order = sorted(names(c), key=lambda k: avg(Q0, k))
        for k in order: print(f"   {k:38s} miss {avg(Q0, k):6.2f}   last 8 {avg(Q0[-8:], k):6.2f}   ours closer {wins(Q0, k)} of {len(Q0)}")
        print("  hardest:", order[0]); cuts(order[0])
        if c == "A": hard = order[0]
    print("\nSIDE VERSIONS and grade B forms against", hard)
    for k in names("S") + names("B"): print(f"   {k:38s} miss {avg(Q0, k):6.2f}  closer than rival {sum(miss(q, k) < miss(q, hard) for q in Q0)}  last 8: {sum(miss(q, k) < miss(q, hard) for q in Q0[-8:])}")
    F = [q for q in Q0 if T[q]["an"]]
    print("\nAnalysts' figure, last quarters only:", F, f"miss {avg(F, 'an'):.2f}, ours {avg(F, 'main'):.2f}, closer {wins(F, 'an')} of {len(F)}")
    print("Lean of ours, mean signed miss:", round(sum(T[q]["main"] / T[q]["act"] - 1 for q in Q0) / len(Q0) * 100, 2))
    print("Closer quarter by quarter (1 = ours):", " ".join(f"{q}:{int(miss(q, 'main') < miss(q, hard))}" for q in al))
    if "--detail" in sys.argv:
        for q in al: print(q, round(T[q]["act"]), *(f"{(T[q][k] / T[q]['act'] - 1) * 100:+.1f}" for k in ("main", hard, "B1 cars only", "B3 last quarter x change in cars")), [round(v, 3) for v in T[q]["x"]])
if __name__ == "__main__": main()
