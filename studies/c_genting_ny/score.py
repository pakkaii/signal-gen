"""Scores the frozen forecasts. Reads data/revenue.csv, data/signal.csv and data/fx.csv (all local). Prints totals and who was closer."""
import csv, pathlib, sys, math, calendar
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
def rows(f): return list(csv.DictReader(open(H / "data" / f, encoding="utf-8")))
qs = [f"{y}Q{q}" for y in range(2011, 2027) for q in range(1, 5)]
def back(q, n): return qs[qs.index(q) - n] if qs.index(q) >= n else None
R = {r["quarter"]: float(r["segment_rm_mil"]) for r in rows("revenue.csv") if r["segment_rm_mil"] and r["quarter"] >= "2012Q1"}
FX = {r["quarter"]: float(r["myr_per_usd"]) for r in rows("fx.csv")}
M = {r["month"]: {k: float(v or 0) / 1e6 for k, v in r.items() if k != "month"} for r in rows("signal.csv")}
D = {q: R[q] / FX[q] for q in R}
def ny(q, months=(1, 2, 3), nassau=True, empire=True, extra=True):
    y, n, t = q[:4], int(q[5]), 0
    for m in months:
        k = f"{y}-{3 * (n - 1) + m:02d}"; r = M[k]
        t += r["rw_commission"] + (r["rw_marketing"] + r["rw_capital"] if extra else 0) + r["rwc_ggr"]
        if nassau: t += r["nas_commission"] + (r["nas_marketing"] + r["nas_capital"] if extra else 0)
        w = 0 if k < "2025-05" else .5 if k == "2025-05" else 1
        if empire and w: t += w * (r["cat_ggr"] + r["hv_commission"])
    return t
def split(q, **kw):
    b, a, n = D[back(q, 4)], ny(back(q, 4), **kw), ny(q, **kw)
    return (b - a + n if a < b else b * n / a) * FX[q]
CH = {"2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"}
def forecasts(q):
    f, d1, d2, d4 = FX[q], D[back(q, 1)], D[back(q, 2)] if back(q, 2) in D else None, D[back(q, 4)]
    d5, d8, d9 = (D.get(back(q, k)) if back(q, k) else None for k in (5, 8, 9))
    g = d1 / d5 if d5 else 1; gr = R[back(q, 1)] / R[back(q, 5)] if d5 else 1
    st = [a / b for a, b in ((d4, d5), (d8, d9)) if a and b]; step = math.exp(sum(map(math.log, st)) / len(st)) if st else None
    l4 = sum(D[back(q, i)] for i in range(1, 5)); p4 = [D.get(back(q, i)) if back(q, i) else None for i in range(5, 9)]
    A = {"A1 year ago, ringgit": R[back(q, 4)], "A2 year ago": d4 * f, "A3 last quarter, ringgit": R[back(q, 1)], "A4 last quarter": d1 * f,
         "A5 year ago x latest growth, ringgit": R[back(q, 4)] * gr if d5 else d4 * f, "A6 year ago x latest growth": d4 * g * f,
         "A7 same quarter, two-year average": (d4 + d8) / 2 * f if d8 else d4 * f, "A8 half year ago, half last quarter": (d4 + d1) / 2 * f,
         "A9 last quarter x usual step": d1 * step * f if step else d4 * f, "A10 year ago x half latest growth": d4 * (1 + (g - 1) / 2) * f,
         "A11 year ago x growth of last four": d4 * l4 / sum(p4) * f if all(p4) else d4 * f, "A12 average of last four": l4 / 4 * f}
    A["A13 average of A2, A4, A6"] = (A["A2 year ago"] + A["A4 last quarter"] + A["A6 year ago x latest growth"]) / 3
    grown = {"2025Q3": d1 + (d1 - d2) * 45 / 46, "2026Q3": d1 + (d1 - d2) * 27 / 64}.get(q, d1) if d2 else d1
    law = 50 / 47 if "2019Q2" <= q <= "2020Q1" else 1
    for i, k in enumerate(("A2 year ago", "A6 year ago x latest growth", "A7 same quarter, two-year average", "A8 half year ago, half last quarter", "A13 average of A2, A4, A6")):
        s = k.split()[0]
        A[f"A{20 + i} {s}, knowing the changes"] = grown * f if q in CH else A[k] * (law if s == "A2" else 1)
        A[f"A{30 + i} {s}, last quarter in changes"] = d1 * f if q in CH else A[k]
    main = split(q); n1, n4, n0 = ny(back(q, 1)), ny(back(q, 4)), ny(q)
    B = {"B1 year ago x NY growth": d4 * n0 / n4 * f, "B2 main without currency": R[back(q, 4)] + (n0 - n4) * FX[back(q, 4)], "B3 last quarter + NY change": (d1 - n1 + n0) * f,
         "B4 main without Nassau": split(q, nassau=False), "B5 main without Catskills, Hudson": split(q, empire=False), "B6 last quarter x NY change": d1 * n0 / n1 * f}
    two = dict(months=(1, 2)); V = {"S1 main, first two months": (d4 + 1.5 * (ny(q, **two) - ny(back(q, 4), **two))) * f, "S2 main, commission only": split(q, extra=False),
         "S3 average of main and B3": (main + B["B3 last quarter + NY change"]) / 2}
    return main, A, B, V, n4 / d4
def main():
    T, dropped = {}, []
    for q in qs:
        if not ("2013Q1" <= q <= "2019Q4" or "2024Q1" <= q <= "2026Q3"): continue
        try: m, A, B, V, s = forecasts(q); act = R[q]
        except (KeyError, TypeError, ZeroDivisionError) as e: dropped.append((q, repr(e))); continue
        T[q] = {"main": m, "s": s, "act": act, **A, **B, **V}
    names = lambda c: [k for k in next(iter(T.values())) if k[0] == c and k[1:2].isdigit()]
    miss = lambda q, k: abs(T[q][k] / T[q]["act"] - 1) * 100
    avg = lambda Q, k: sum(miss(q, k) for q in Q) / len(Q)
    wins = lambda Q, k: sum(miss(q, "main") < miss(q, k) for q in Q)
    al = list(T); big = [q for q in al if "2015" <= q[:4] <= "2017" or q >= "2024"]; C = [q for q in big if q not in ("2025Q2", "2026Q2")]
    seen = ("2015Q4", "2016Q3", "2016Q4", "2017Q4", "2024Q4", "2025Q3", "2026Q3")
    print("dropped:", dropped); print("scored", len(al), "| at 15% or more", len(big), "| counted", len(C), C[0], "to", C[-1])
    def verdict(w, n, l8, a, b):
        if n < 12: return "too few quarters"
        if w / n >= .7 and l8 >= 5 and a < b: return "worth building"
        return "build with caution" if a <= .9 * b and w / n >= .5 else "skip"
    def cuts(k):
        c = {"counted": C, "last 8": C[-8:], "with the two left-out quarters": big, "all 39": al, "2015 to 2017": [q for q in C if q < "2018"], "2024 on": [q for q in C if q > "2023Z"],
             "without Q2 2025 to Q3 2026": [q for q in C if q < "2025Q2"], "without Q3 2026": C[:-1], "without quarters partly seen": [q for q in C if q not in seen],
             "2013, 2014, 2018, 2019 (under 15%)": [q for q in al if q not in big], "all 39 without the changes": [q for q in al if q < "2025Q2"]}
        for n, Q in c.items():
            if Q: print(f"   {n:38s} n={len(Q):2d}  ours {avg(Q, 'main'):6.2f}  rival {avg(Q, k):6.2f}  won {wins(Q, k)}")
        w = wins(C, k); l8 = wins(C[-8:], k); a, b = avg(C, "main"), avg(C, k)
        v = verdict(w, len(C), l8, a, b); f = verdict(w - 1, len(C), max(0, l8 - 1), a, b)
        def rest(q): Q = [x for x in C if x != q]; return verdict(wins(Q, k), len(Q), wins(Q[-8:], k), avg(Q, "main"), avg(Q, k))
        print("   VERDICT:", v, "| with one win flipped:", f, "| single quarters whose removal changes it:", [q for q in C if rest(q) != v])
    for c, t in (("A", "GRADE A, no state data"), ("B", "GRADE B, shorter forms")):
        print("\n" + t); order = sorted(names(c), key=lambda k: avg(C, k))
        for k in order: print(f"   {k:42s} miss {avg(C, k):6.2f}   ours closer {wins(C, k)} of {len(C)}   | all 39: {avg(al, k):6.2f}, {wins(al, k)}")
        print("  hardest:", order[0]); cuts(order[0])
        if c == "A":
            hard = order[0]; o17 = [q for q in C if q < "2025Q2"]
            for nm, Q in (("last 8", C[-8:]), ("without the changes", o17), ("all 39", al)):
                h = min(names("A"), key=lambda k: avg(Q, k)); print(f"  hardest on {nm}: {h}, miss {avg(Q, h):.2f}, ours {avg(Q, 'main'):.2f}, ours closer {wins(Q, h)} of {len(Q)}")
    print("\nSIDE VERSIONS against", hard)
    for k in names("S"): print(f"   {k:42s} miss {avg(C, k):6.2f}  rival {avg(C, hard):6.2f}  closer {sum(miss(q, k) < miss(q, hard) for q in C)} of {len(C)}")
    print("\nCloser quarter by quarter (1 = ours):", " ".join(f"{q}:{int(miss(q, 'main') < miss(q, hard))}" for q in al))
    print("Average signed miss of ours, counted:", round(sum(T[q]["main"] / T[q]["act"] - 1 for q in C) / len(C) * 100, 2))
    print("NY as a part of the year-ago segment, lowest, middle, highest:", *[round(sorted(T[q]["s"] for q in al)[i], 2) for i in (0, len(al) // 2, -1)])
    if "--detail" in sys.argv:
        for q in al: print(q, round(T[q]["act"], 1), {k: round((T[q][k] / T[q]["act"] - 1) * 100, 1) for k in ("main", hard, *names("B"))}, round(T[q]["s"], 2))
if __name__ == "__main__": main()
