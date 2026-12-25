"""Scores the frozen forecast of Getlink's quarterly Shuttle revenue. Reads traffic.csv, revenue.csv, fx_quarterly.csv,
guidance.csv (if any). Nothing is fitted."""
import csv, datetime as dt, os, random, statistics as st, sys

def rd(f): return list(csv.DictReader(open(f, encoding="utf-8")))
def back(p, n): i = int(p[:4]) * 4 + int(p[5]) - 1 - n; return f"{i // 4}Q{i % 4 + 1}"
FX = {r["period"]: float(r["eur_per_gbp"]) for r in rd("fx_quarterly.csv")}
REV = {r["period"]: float(r["quarter_eur_m"]) for r in rd("revenue.csv")}
REL = {r["period"]: dt.date.fromisoformat(r["release_date"]) for r in rd("revenue.csv")}
# traffic: january-to-date counts, this year (now) and last year (before), as printed in one document
T = {r["period"]: r for r in rd("traffic.csv")}
def vol(p):
    """trucks, cars this year; trucks, cars a year earlier, for the quarter"""
    k = ["trucks_ytd", "cars_ytd", "trucks_ytd_last_year", "cars_ytd_last_year"]
    if p not in T: return None
    a = [float(T[p][x]) for x in k]
    if p[5] == "1": return a
    b = back(p, 1)
    return [x - float(T[b][y]) for x, y in zip(a, k)] if b in T else None
NOTICE = {p: dt.date.fromisoformat(r["printed"]) for p, r in T.items() if r["kind"] == "notice"}
GUIDE = {r["period"]: float(r["shuttle_eur_m"]) for r in rd("guidance.csv")} if os.path.exists("guidance.csv") else {}

def forecasts(p, w=2.0, s=0.5):
    if p not in NOTICE or p not in REV or not vol(p): return None
    fd = NOTICE[p]; last = back(p, 1)
    if fd >= REL[p]: return None                                  # notice not ahead of the revenue
    known = {x: v for x, v in REV.items() if REL[x] < fd}
    if last not in known or back(p, 4) not in known: return None
    fxg = lambda x: 1 - s + s * FX[x] / FX[back(x, 4)]
    def vg(x, ww): t, c, t0, c0 = vol(x); return (ww * t + c) / (ww * t0 + c0)
    def yg(x):
        if x in known and back(x, 4) in known and vol(x): return known[x] / known[back(x, 4)] / fxg(x) / vg(x, w)
    ya = known[back(p, 4)]; o = {"last_quarter": known[last], "year_ago": ya, "year_ago_fx": ya * fxg(p)}
    o["S1"] = ya * fxg(p) * vg(p, w)
    if yg(last): o["MAIN"] = o["S1"] * yg(last)
    y4 = [yg(back(p, i)) for i in range(1, 5)]
    if None not in y4: o["S2"] = o["S1"] * sum(y4) / 4
    v, l = vol(p), vol(last)
    if l: o["S3"] = known[last] * (w * v[0] + v[1]) / (w * l[0] + l[1]) * (1 - s + s * FX[p] / FX[last])
    if back(last, 4) in known:
        g = known[last] / known[back(last, 4)]
        o["year_ago_x_growth"] = ya * g; o["year_ago_fx_x_growth"] = ya * fxg(p) * g / fxg(last)
    if back(p, 8) in known: o["avg_two_years"] = (ya + known[back(p, 8)]) / 2
    o["all_vehicles"] = ya * fxg(p) * vg(p, 1)
    if p in GUIDE: o["guidance"] = GUIDE[p]
    return o

PLAIN = ["last_quarter", "year_ago", "year_ago_x_growth", "avg_two_years", "year_ago_fx", "year_ago_fx_x_growth"]
RIV = PLAIN + ["all_vehicles"]; OURS = ["MAIN", "S1", "S2", "S3"]
def run(w=2.0, s=0.5):
    F = {p: forecasts(p, w, s) for p in sorted(REV)}
    return {p: f for p, f in F.items() if f and "MAIN" in f and all(r in f for r in RIV)}
F = run()
def miss(p, n, G=None): f = (G or F)[p]; return abs(f[n] / REV[p] - 1) * 100
def avg(ps, n, G=None): return sum(miss(p, n, G) for p in ps) / len(ps)
def wins(ps, a, b): return sum(miss(p, a) < miss(p, b) for p in ps)
crisis = lambda p: "2020" <= p[:4] <= "2023"
C = [p for p in F if not crisis(p)]

def line(name, ps, *hard):
    if ps: print(f"  {name:42s} n={len(ps):2d}  MAIN {avg(ps,'MAIN'):5.2f}%" + "".join(f" | {h} {avg(ps,h):5.2f}% won {wins(ps,'MAIN',h)}" for h in hard))

if __name__ == "__main__":
    hard = min(RIV, key=lambda n: avg(C, n)); plain = min(PLAIN, key=lambda n: avg(C, n))
    print("counted quarters:", len(C), C[0], "to", C[-1], "\nhardest simple forecast:", hard, "\nhardest that does not use the counts:", plain)
    left = [p for p in sorted(REV) if p >= "2016" and p not in F]; print("quarters from 2016 without a full set of forecasts:", left)
    print("\nquarter   reported lead " + " ".join(f"{n[:13]:>13s}" for n in OURS + RIV))
    with open("periods.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh); wr.writerow(["period", "reported_eur_m", "notice_date", "release_date", "lead_days"] + OURS + RIV)
        for p in F:
            ld = (REL[p] - NOTICE[p]).days
            print(p, f"{REV[p]:9.1f} {ld:4d} ", " ".join(f"{(F[p][n]/REV[p]-1)*100:+12.2f}%" if n in F[p] else " " * 13 for n in OURS + RIV))
            wr.writerow([p, REV[p], NOTICE[p], REL[p], ld] + [round(F[p][n], 1) if n in F[p] else "" for n in OURS + RIV])
    for name, ps in [("COUNTED (outside 2020 to 2023)", C), ("last 8", C[-8:]), ("all quarters", list(F)), ("2020 to 2023, not counted", [p for p in F if crisis(p)])]:
        if not ps: continue
        print(f"\n== {name}: {len(ps)}")
        for n in OURS + RIV:
            ok = [p for p in ps if n in F[p]]
            if ok: print(f"  {n:22s} n={len(ok):2d} average miss {avg(ok, n):6.2f}%  against {hard}: won {wins(ok, n, hard):2d}  against {plain}: won {wins(ok, n, plain):2d}")
    print("\n== apart")
    line("2016 to 2019", [p for p in C if p < "2020"], hard, plain); line("2024 on", [p for p in C if p > "2023"], hard, plain)
    line("without Q3 2024 and Q3 2026 (partly seen)", [p for p in C if p not in ("2024Q3", "2026Q3")], hard, plain)
    line("without Q1, Q2, Q4 2019", [p for p in C if p not in ("2019Q1", "2019Q2", "2019Q4")], hard, plain)
    line("without 2016", [p for p in C if p[:4] != "2016"], hard, plain)
    for k in "1234": line("quarter " + k, [p for p in C if p[5] == k], hard, plain)
    print("\nleave one out:"); r = {x: (avg([p for p in C if p != x], "MAIN") / avg([p for p in C if p != x], hard), wins([p for p in C if p != x], "MAIN", hard)) for x in C}
    print("  miss ratio from", round(min(v[0] for v in r.values()), 3), "to", round(max(v[0] for v in r.values()), 3), " all:", {k: (round(a, 2), b) for k, (a, b) in r.items()})
    print("\nother settings (cannot change the verdict):")
    for w, s in [(1, .5), (1.5, .5), (3, .5), (4, .5), (2, .4), (2, .6)]:
        G = run(w, s); print(f"  truck weight {w}, sterling {s}: MAIN {avg(C,'MAIN',G):.2f}%, last 8 {avg(C[-8:],'MAIN',G):.2f}%, won {sum(miss(p,'MAIN',G) < miss(p,hard) for p in C)} of {len(C)} against {hard}")
    print("\nlast eight misses of MAIN:", [round((F[p]["MAIN"] / REV[p] - 1) * 100, 1) for p in C[-8:]])
    move = [abs(REV[p] / REV[back(p, 4)] - 1) * 100 for p in C]; print("average year-on-year move of the figure:", round(sum(move) / len(move), 1), "%")
    random.seed(1); w = [sum(abs(F[p]["MAIN"] * (1 + random.gauss(0, .01)) / REV[p] - 1) * 100 < miss(p, hard) for p in C) for _ in range(5000)]
    print("with 1% random error: middle wins", st.median(w), "of", len(C), "; share of trials with 70% won:", round(sum(x >= .7 * len(C) for x in w) / len(w), 2))
