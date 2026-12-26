"""Scores the frozen forecasts. Reads data/revenue.csv and data/signal.csv (both local). Prints totals and who was closer."""
import csv, pathlib, sys, math
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
def rows(f): return list(csv.DictReader(open(H / "data" / f, encoding="utf-8")))
qs = [f"{y}Q{q}" for y in range(2010, 2027) for q in range(1, 5)]
def back(q, n): return qs[qs.index(q) - n] if qs.index(q) >= n else None
R = {r["quarter"]: {k: float(v) for k, v in r.items() if k in ("car", "latvia", "lithuania") and v} for r in rows("revenue.csv")}
S = {r["month"]: (float(r["kia"]), float(r["all_makes"])) for r in rows("signal.csv")}
def rev(q): return R[q]["car"]
def cnt(q, months, j):            # j 0 = Kia, 1 = all makes; months = which months of the quarter
    y, n = q[:4], int(q[5])
    return sum(S[f"{y}-{3 * (n - 1) + m:02d}"][j] for m in months)
def owned(q): return {"2026Q1": 21 / 90}.get(q, 1.0 if q >= "2026Q2" else 0.0)
def forecasts(q):
    L, Y, LY = rev(back(q, 1)), rev(back(q, 4)), rev(back(q, 5)); g = L / LY
    last4 = [back(q, i) for i in range(1, 5)]; prev4 = [back(q, i) for i in range(5, 9)]
    s = 1 - sum(R[x]["latvia"] + R[x]["lithuania"] for x in last4) / sum(rev(x) for x in last4); s = min(1, max(0, s))
    st = []
    for k in (4, 8, 12):
        a, b = back(q, k), back(q, k + 1)
        if a and b and a in R and b in R: st.append(rev(a) / rev(b))
    step = math.exp(sum(map(math.log, st)) / len(st))
    u = [cnt(q, (1, 2), j) / cnt(back(q, 4), (1, 2), j) for j in (0, 1)]
    ulast = cnt(back(q, 1), (1, 2, 3), 0) / cnt(back(q, 5), (1, 2, 3), 0)
    buy = 0.33 * (owned(q) - owned(back(q, 1)))
    A = {"A1 last quarter": L, "A2 year ago": Y, "A3 year ago x latest growth": Y * g,
         "A4 year ago x growth of last four": Y * sum(map(rev, last4)) / sum(map(rev, prev4)),
         "A5 last quarter x usual step": L * step, "A6 half and half": (Y + L) / 2,
         "A7 same quarter, two-year average": (Y + rev(back(q, 8))) / 2, "A8 average of last four": sum(map(rev, last4)) / 4,
         "A9 year ago x half latest growth": Y * (1 + (g - 1) / 2), "A10 main without the signal": Y * (s + (1 - s) * g),
         "A11 latest growth with known purchase": Y * (g + buy)}
    B = {"B1 year ago x Kia growth": Y * u[0], "B2 main, half and half": Y * (u[0] + g) / 2, "B3 main, rest at year ago": Y * (s * u[0] + 1 - s),
         "B4 last quarter x Kia change": L * (s * (cnt(q, (1, 2), 0) / 2) / (cnt(back(q, 1), (1, 2, 3), 0) / 3) + 1 - s),
         "B5 main, all makes": Y * (s * u[1] + (1 - s) * g), "B6 year ago x all-makes growth": Y * u[1]}
    main = Y * (s * u[0] + (1 - s) * g)
    V = {"S2 acceleration": Y * g * (u[0] / ulast) ** s, "S3 main with known purchase": main + Y * buy}
    try: V["S1 full quarter (not proven in time)"] = Y * (s * cnt(q, (1, 2, 3), 0) / cnt(back(q, 4), (1, 2, 3), 0) + (1 - s) * g)
    except KeyError: pass
    return main, A, B, V, s, u
def main():
    T, dropped = {}, []
    for q in qs:
        if q < "2013Q1" or q > "2026Q3": continue
        try: m, A, B, V, s, u = forecasts(q); act = rev(q)
        except (KeyError, TypeError, ZeroDivisionError, ValueError) as e: dropped.append((q, repr(e))); continue
        T[q] = {"main": m, "s": s, "u": u, "act": act, **A, **B, **V}
    names = lambda c: [k for k in next(iter(T.values())) if k[0] == c and k[1:2].isdigit()]
    miss = lambda q, k: abs(T[q][k] / T[q]["act"] - 1) * 100
    avg = lambda Q, k: sum(miss(q, k) for q in Q) / len(Q)
    wins = lambda Q, k: sum(miss(q, "main") < miss(q, k) for q in Q)
    al = list(T); C = [q for q in al if not "2020" <= q[:4] <= "2023"]
    print("dropped:", dropped); print("scored", len(al), "counted", len(C), C[0], "to", C[-1])
    def verdict(w, n, l8, a, b):
        if n < 12: return "too few quarters"
        if w / n >= .7 and l8 >= 5 and a < b: return "worth building"
        return "build with caution" if a <= .9 * b and w / n >= .5 else "skip"
    def cuts(k):
        c = {"counted": C, "last 8": C[-8:], "all": al, "2020 to 2023": [q for q in al if q not in C], "2013 to 2019": [q for q in C if q < "2020"], "2024 on": [q for q in C if q > "2023Z"],
             "without quarters seen before": [q for q in C if q not in ("2025Q2", "2025Q3", "2026Q1", "2026Q2")],
             "without 2013Q1-Q2 (Viking purchase)": [q for q in C if q > "2013Q2"], "without 2024Q4-2025Q4 (car tax)": [q for q in C if not "2024Q4" <= q <= "2025Q4"],
             "without 2026 (rebound, purchase)": [q for q in C if q < "2026"]}
        for n, Q in c.items(): print(f"   {n:38s} n={len(Q):2d}  ours {avg(Q, 'main'):6.2f}  rival {avg(Q, k):6.2f}  won {wins(Q, k)}")
        w = wins(C, k); l8 = wins(C[-8:], k); a, b = avg(C, "main"), avg(C, k)
        v = verdict(w, len(C), l8, a, b); f = verdict(w - 1, len(C), max(0, l8 - 1), a, b)
        lo = [q for q in C if verdict(wins([x for x in C if x != q], k), len(C) - 1, wins([x for x in C if x != q][-8:], k), avg([x for x in C if x != q], "main"), avg([x for x in C if x != q], k)) != v]
        print("   VERDICT:", v, "| with one win flipped:", f, "| single quarters whose removal changes it:", lo)
    for c, t in (("A", "GRADE A, no registrations"), ("B", "GRADE B, shorter forms")):
        print("\n" + t); order = sorted(names(c), key=lambda k: avg(C, k))
        for k in order: print(f"   {k:42s} miss {avg(C, k):6.2f}   ours closer {wins(C, k)} of {len(C)}")
        print("  hardest:", order[0]); cuts(order[0])
        if c == "A": hard = order[0]
    print("\nSIDE VERSIONS against", hard)
    for k in names("S"):
        Q = [q for q in C if k in T[q]]; print(f"   {k:42s} n={len(Q)} miss {avg(Q, k):6.2f}  rival {avg(Q, hard):6.2f}  closer {sum(miss(q, k) < miss(q, hard) for q in Q)}")
    print("\nCloser quarter by quarter (1 = ours):", " ".join(f"{q}:{int(miss(q, 'main') < miss(q, hard))}" for q in al))
    print("Estonian part s, first, middle, last: ", *[round(T[al[i]]["s"], 2) for i in (0, len(al) // 2, -1)])
    if "--detail" in sys.argv:
        for q in al: print(q, {k: round(v, 2) if isinstance(v, float) and v < 50 else v if not isinstance(v, float) else round(v) for k, v in T[q].items() if k in ("act", "main", "s", "u", hard)})
if __name__ == "__main__": main()
