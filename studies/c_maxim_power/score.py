"""Scores the frozen forecast of Maxim Power's quarterly revenue. Nothing is fitted. Written before the figures were tabled.
Reads data/hourly.csv (hour, price, HRM output; local), data/gas.csv (monthly Alberta gas price; local) and company.csv (printed figures)."""
import csv, datetime as dt, itertools, sys
sys.stdout.reconfigure(encoding="utf-8")
rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
qs = lambda d: f"{d.year}Q{(d.month + 2) // 3}"
def back(q, n=1): i = int(q[:4]) * 4 + int(q[5]) - 1 - n; return f"{i // 4}Q{i % 4 + 1}"
OLD = ["2018Q3", "2018Q4", "2019Q1", "2019Q2", "2019Q3", "2019Q4"]
NEW = [f"{y}Q{k}" for y in (2024, 2025, 2026) for k in (1, 2, 3, 4)][:11]
Q = OLD + NEW
NO_YA = {"2018Q3", "2018Q4", "2019Q1", "2019Q2", "2024Q1", "2024Q2", "2024Q3"}
SIZE = {"2018Q2": 150, "2018Q3": 150, "2018Q4": 150, "2019Q1": 70, "2019Q2": 70, "2019Q3": 80, "2019Q4": 90}
D = dt.date
OUT = {"2024Q2": (D(2024, 5, 25), D(2024, 6, 10)), "2024Q4": (D(2024, 10, 1), D(2024, 10, 14))}

H = {}                                                        # quarter -> [(date, price, output or None)]
for r in rd("data/hourly.csv"):
    d = dt.date.fromisoformat(r["date"])
    if d < D(2018, 6, 13) and d.year == 2018 and d.month >= 4: continue            # the plant restarted on 13 June 2018
    H.setdefault(qs(d), []).append((d, float(r["price"]), float(r["mwh"]) if r["mwh"] else None))
GAS = {(int(r["year"]), int(r["month"])): float(r["cad_per_gj"]) for r in rd("data/gas.csv")}
C = {r["quarter"]: r for r in rd("company.csv")}
num = lambda q, k: float(C[q][k]) if q in C and C[q].get(k) not in (None, "") else None

def rev(q): return num(q, "revenue_kcad") * (91 / 18 if q == "2018Q2" else 1)        # thousand dollars
def P(q): return sum(p for _, p, _ in H[q]) / len(H[q])
def meter(q): return sum(m or 0 for _, _, m in H[q])
def main(q): return sum((m or 0) * p for _, p, m in H[q]) / 1000
def has_meter(q): return q in H and sum(m is not None for _, _, m in H[q]) > 0.9 * len(H[q])
first = lambda q: "2018Q2" if q < "2020" else "2023Q4"
def earlier(q, n): return [b for b in (back(q, i) for i in range(1, n + 1)) if b >= first(q)]

def gas(d, true):                                             # last month of the quarter is not yet in print: carry the middle month on
    m = d.month - 1 if d.month % 3 == 0 and not true else d.month
    return GAS[(d.year, m)]
def r3(q, L, true, moved):
    """price rule for quarter q, with the costs printed for the quarter before; thousand dollars"""
    b = back(q); new = q >= "2023Q4"; size = 300 if new else SIZE[q]
    if new:
        b = max(b, "2023Q4"); hr = num(b, "gas_gj") / num(b, "mwh"); cc = num(b, "carbon_kcad") * 1000 / num(b, "mwh")
        cost = lambda d: hr * gas(d, true) + cc
    else:
        b = max(b, "2018Q2"); f = num(b, "fuel_kcad") * 1000 / num(b, "mwh"); y, k = int(b[:4]), int(b[5])
        g0 = sum(GAS[(y, m)] for m in range(3 * k - 2, 3 * k + 1)) / 3
        cost = lambda d: f * (gas(d, true) / g0 if moved else 1)
    o = OUT.get(q) or ((D(2025, 10, 1), D(2025, 10, 1) + dt.timedelta(L - 1)) if q == "2025Q4" else None)
    s = sum(size * p for d, p, _ in H[q] if p > cost(d) and not (o and o[0] <= d <= o[1])) / 1000
    return s * (91 / 18 if q == "2018Q2" else 1)

def rivals(q):
    b, y = back(q), back(q, 4); ya = q not in NO_YA; h = len(H[q]); o = {}
    o["last"] = rev(b); o["ya"] = rev(y) if ya else o["last"]; o["half"] = (o["last"] + o["ya"]) / 2
    o["ya_growth"] = o["ya"] * rev(b) / rev(back(q, 5)) if ya and b not in NO_YA and back(q, 5) >= first(q) else o["ya"]
    for n in (3, 4, 6): E = earlier(q, n); o[f"avg{n}"] = sum(map(rev, E)) / len(E)
    o["last_p"] = rev(b) * P(q) / P(b); o["ya_p"] = rev(y) * P(q) / P(y) if ya else o["last_p"]; o["half_p"] = (o["last_p"] + o["ya_p"]) / 2
    for n in (3, 4, 6): E = earlier(q, n); o[f"avg{n}_p"] = sum(rev(e) / P(e) for e in E) / len(E) * P(q)
    def output_rule(e): return num(e, "mwh") / len(H[e]) * h * P(q) * num(e, "realised") / P(e) / 1000
    o["out"] = output_rule(b); o["out_ya"] = output_rule(y) if ya else o["out"]
    rules = {}
    for L, true, moved in itertools.product((14, 28, 42), (0, 1), (0, 1)):
        n = f"L{L}{'t' if true else ''}{'g' if moved else ''}"; f = lambda e: r3(e, L, true, moved); x = f(q)
        av = num(b, "availability"); rules[f"R3_{n}"] = x; rules[f"R3_{n}_90"] = x * .9; rules[f"R3_{n}_av"] = x * (av / 100 if av else .9)
        rules[f"R3_{n}_last"] = x * rev(b) / f(b); rules[f"R3_{n}_ya"] = x * rev(y) / f(y) if ya else rules[f"R3_{n}_last"]
        for k in (3, 4, 6): E = earlier(q, k); rules[f"R3_{n}_avg{k}"] = x * sum(rev(e) / f(e) for e in E) / len(E)
    o.update(rules); base = ["last_p", "avg4_p", "out", "half_p"]
    for a, c in itertools.combinations(base, 2): o[f"{a}+{c}"] = (o[a] + o[c]) / 2
    for a in base:
        for c in rules: o[f"{a}+{c}"] = (o[a] + o[c]) / 2
    return o
def ours(q):
    b = back(q); m = main(q); k = has_meter(b) and b >= first(q) and b != "2018Q2"
    o = {"MAIN": m, "S1_gap": m + (rev(b) - main(b) if k else 0), "S2_mustrun": m + (num(b, "mustrun_kcad") or 0), "S3_ratio": m * (rev(b) / main(b) if k else 1)}
    G = meter(q); o["B_output_x_avg_price"] = G * P(q) / 1000; o["B_output_x_last_realised"] = G * num(b, "realised") / 1000
    o["B_output_x_last_realised_x_price"] = o["B_output_x_last_realised"] * P(q) / P(b)
    per = num(b, "mwh") / len(H[b]) * len(H[q]); o["B_last_x_output_x_price"] = rev(b) * G / per * P(q) / P(b)
    return o

if __name__ == "__main__":
    A = {q: num(q, "revenue_kcad") for q in Q}; O = {q: ours(q) for q in Q}; R = {q: rivals(q) for q in Q}
    miss = lambda f, q: abs(f - A[q]) / A[q] * 100
    avg = lambda T, k, S: sum(miss(T[q][k], q) for q in S) / len(S)
    names = list(R[Q[0]]); hard = min(names, key=lambda k: avg(R, k, Q))
    wins = lambda k, r, S, T=R: sum(miss(O[q][k], q) < miss(T[q][r], q) for q in S)
    print(f"{len(names)} rivals; hardest on the {len(Q)} counted quarters: {hard}")
    print("missing meter hours:", {q: sum(m is None for _, _, m in H[q]) for q in Q if any(m is None for _, _, m in H[q])} or "none")
    print("\nquarter  results     reported  ours    miss%   hardest  miss%  won")
    for q in Q: print(q, C[q]["results"], f"{A[q]:8.0f} {O[q]['MAIN']:8.0f} {(O[q]['MAIN'] / A[q] - 1) * 100:+7.2f} {R[q][hard]:8.0f} {(R[q][hard] / A[q] - 1) * 100:+7.1f}  {'yes' if wins('MAIN', hard, [q]) else 'NO'}")
    seen2 = {"2025Q3", "2026Q3"}; seen = seen2 | {"2024Q1", "2025Q1", "2025Q4", "2026Q1", "2026Q2"}
    G = {"all": Q, "last 8": Q[-8:], "without the 2 lined up": [q for q in Q if q not in seen2], "without all seen": [q for q in Q if q not in seen], "old plant": OLD, "new plant": NEW}
    print("\ngroup, quarters, our miss, hardest's miss, won | hardest within the group, its miss, won")
    for g, S in G.items():
        h2 = min(names, key=lambda k: avg(R, k, S)); print(f"{g:24s} {len(S):2d} {avg(O, 'MAIN', S):6.2f} {avg(R, hard, S):6.2f} {wins('MAIN', hard, S):2d} | {h2} {avg(R, h2, S):.2f} {wins('MAIN', h2, S)}")
    n, w, w8, a, b = len(Q), wins("MAIN", hard, Q), wins("MAIN", hard, Q[-8:]), avg(O, "MAIN", Q), avg(R, hard, Q)
    v = lambda w: "worth building" if w >= .7 * n and w8 >= 5 and a < b else "build with caution" if a <= .9 * b and w >= n / 2 else "skip"
    print(f"\nVERDICT by the bar: {v(w)}; with one win flipped: {v(w - 1)}")
    print("\nrivals (single ones), average miss, our wins"); S = sorted((k for k in names if "+" not in k), key=lambda k: avg(R, k, Q))
    show = S[:12] + [k for k in S[12:] if not k.startswith("R3")] + ["R3_L28", "R3_L28_90", "R3_L28_av"]
    for k in dict.fromkeys(show): print(f"  {k:16s} {avg(R, k, Q):6.2f} {wins('MAIN', k, Q):3d}")
    print("best joined:"); [print(f"  {k:30s} {avg(R, k, Q):6.2f} {wins('MAIN', k, Q):3d}") for k in sorted((k for k in names if "+" in k), key=lambda k: avg(R, k, Q))[:5]]
    print("\nour other forms: average miss, last 8, wins against the hardest, main's wins against it")
    for k in O[Q[0]]: print(f"  {k:34s} {avg(O, k, Q):6.2f} {avg(O, k, Q[-8:]):6.2f} {wins(k, hard, Q):3d} {sum(miss(O[q]['MAIN'], q) < miss(O[q][k], q) for q in Q):3d}")
