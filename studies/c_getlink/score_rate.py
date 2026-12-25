"""Amendment A1: the main formula with currency handled the way the company does it (year to date at the average rate since January)."""
import score as S
from score import back, vol, REV, REL, NOTICE, F, C
Q = {r["period"]: (float(r["gbp_per_eur_avg"]), int(r["days"])) for r in S.rd("fx_quarterly.csv")}
def ytdp(p): return [f"{p[:4]}Q{j}" for j in range(1, int(p[5]) + 1)]
def R(p): a = [Q[x] for x in ytdp(p)]; return sum(d for _, d in a) / sum(v * d for v, d in a)
fac = lambda p, s=.5: 1 - s + s * R(p) / 1.15
def Y(p): return sum(REV[x] for x in ytdp(p)) if all(x in REV for x in ytdp(p)) else None
def cc(p):
    """the quarter at a constant rate"""
    if Y(p) is None: return None
    return Y(p) / fac(p) - (Y(back(p, 1)) / fac(back(p, 1)) if p[5] != "1" else 0)
def vg(x, w): t, c, t0, c0 = vol(x); return (w * t + c) / (w * t0 + c0)
def back_to_print(p, q):
    if p[5] == "1": return q * fac(p)
    b = back(p, 1); return (Y(b) / fac(b) + q) * fac(p) - Y(b)
G = {}
for p in F:
    l = back(p, 1); a, b, c = cc(back(p, 4)), cc(l), cc(back(l, 4))
    if None in (a, b, c): continue
    G[p] = {"A1": back_to_print(p, a * vg(p, 2) * b / c / vg(l, 2)), "A1_no_yield_growth": back_to_print(p, a * vg(p, 2)),
            "year_ago_x_growth": back_to_print(p, a * b / c), "all_vehicles": back_to_print(p, a * vg(p, 1))}
def m(p, n): return abs(G[p][n] / REV[p] - 1) * 100
if __name__ == "__main__":
    c = [p for p in C if p in G]; N = ["A1", "A1_no_yield_growth", "year_ago_x_growth", "all_vehicles"]
    for name, ps in [("counted", c), ("last 8", c[-8:]), ("2016 to 2019", [p for p in c if p < "2020"]), ("2024 on", [p for p in c if p > "2023"]), ("2020 to 2023", [p for p in G if p not in c])]:
        if not ps: continue
        print(f"\n{name}: {len(ps)} quarters; frozen MAIN {S.avg(ps, 'MAIN'):.2f}%")
        for n in N: print(f"  {n:20s} average miss {sum(m(p, n) for p in ps) / len(ps):5.2f}%   A1 closer in {sum(m(p, 'A1') < m(p, n) for p in ps)}   A1_no_yield_growth closer in {sum(m(p, 'A1_no_yield_growth') < m(p, n) for p in ps)}")
    print("\n" + "\n".join(p + " " + " ".join(f"{(G[p][n] / REV[p] - 1) * 100:+6.2f}%" for n in N) for p in G))
