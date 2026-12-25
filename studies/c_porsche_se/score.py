"""Scores the frozen forecast of Porsche SE's quarterly at-equity result from Volkswagen. Reads pse.csv, vw.csv, guidance.csv. Nothing is fitted. Rules: frozen_choices.json."""
import csv, datetime as dt, random, statistics as st, sys
def rd(f): return [r for r in csv.DictReader(open(f, encoding="utf-8"))]
def lab(i): return f"{i // 4}Q{i % 4 + 1}"
def num(p): return int(p[:4]) * 4 + int(p[5]) - 1
def back(p, n): return lab(num(p) - n)
def day(s): return dt.date.fromisoformat(s)
def quarters(rows, col):
    y = {r["period"]: float(r[col]) for r in rows if r[col] != ""}
    return {p: v - (0 if p[5] == "1" else y[back(p, 1)]) for p, v in y.items() if p[5] == "1" or back(p, 1) in y}
PS, VW = rd("pse.csv"), rd("vw.csv")
A, GR = quarters(PS, "vw_at_equity_ytd"), quarters(PS, "group_result_ytd")          # reported figure; group result after tax (adjusted)
P, G = quarters(VW, "attributable_ytd"), quarters(VW, "goodwill_ytd")
REL = {r["period"]: day(r["release_date"]) for r in PS}; VREL = {r["period"]: day(r["release_date"]) for r in VW}
LATE = {r["period"] for r in VW if r["kind"] != "first print"}
SH = sorted((day(r["release_date"]), float(r["capital_share_pct"]) / 100) for r in PS if r["capital_share_pct"])
GUI = rd("guidance.csv")
def share(d): return [s for x, s in SH if x < d][-1]
def forecast(p):
    if p not in P or p not in A: return None
    fd = VREL[p]; kn = [q for q in A if REL[q] <= fd and q < p]; get = lambda q: A[q] if q in kn else None
    if not kn: return None
    last = max(kn, key=num); L4 = [back(last, i) for i in range(4)]
    if last != back(p, 1) or last not in P: return None
    s = share(fd); sl = lambda q: share(VREL[q]); f = {}
    ch = lambda q, g=1: sl(q) * (P[q] + g * G[q]) - A[q]
    f["MAIN"] = s * (P[p] + G[p]) - ch(last)
    if all(q in P and q in A for q in L4): f["S1"] = s * (P[p] + G[p]) - sum(map(ch, L4)) / 4
    f["S2"] = s * P[p] - ch(last, 0)
    f["last_quarter"] = A[last]; ya, yl, y2 = get(back(p, 4)), get(back(last, 4)), get(back(p, 8))
    if ya is not None:
        f["year_ago"] = ya
        if yl is not None: f["year_ago_x_growth"] = ya * A[last] / yl if min(A[last], yl) > 0 else ya + A[last] - yl
        if y2 is not None: f["avg_two_years"] = (ya + y2) / 2
    g = [r for r in GUI if r["year"] == p[:4] and day(r["printed"]) < fd]
    if g:
        g = max(g, key=lambda r: r["printed"])
        if g["low"]:
            k = int(p[5]); done = sum(GR[f"{p[:4]}Q{j}"] for j in range(1, k))
            f["guidance"] = ((float(g["low"]) + float(g["high"])) / 2 - done) / (5 - k) - (GR[last] - A[last])
    f["plain_ratio"] = P[p] * A[last] / P[last]; f["plain_ratio_goodwill"] = (P[p] + G[p]) * A[last] / (P[last] + G[last])
    f["share_only"] = s * P[p]; f["share_only_goodwill"] = s * (P[p] + G[p])
    b = [abs(A[back(p, i)]) for i in range(1, 5) if back(p, i) in A]
    if len(b) < 4: return None
    return dict(f=f, y=sum(b) / 4, charge=ch(last), share=s, lead=(REL[p] - fd).days, fd=fd)
NOVW = ["last_quarter", "year_ago", "year_ago_x_growth", "avg_two_years"]; WITH = ["plain_ratio", "plain_ratio_goodwill", "share_only", "share_only_goodwill"]
OURS = ["MAIN", "S1", "S2"]; ALL = OURS + NOVW + ["guidance"] + WITH
F = {p: x for p in sorted(A) for x in [forecast(p)] if x}
def e(p, n): return abs(F[p]["f"][n] - A[p]) if n in F[p]["f"] else None
def sc(p, n): return e(p, n) / F[p]["y"] * 100
def has(ps, n): return [p for p in ps if n in F[p]["f"]]
def avg(ps, n, k=sc): return sum(k(p, n) for p in ps) / len(ps) if ps else float("nan")
def pct(p, n): return abs(F[p]["f"][n] / A[p] - 1) * 100
def won(p, a, b, d=0): return abs(F[p]["f"][a] + d - A[p]) < e(p, b) and F[p]["lead"] > 0
counted = [p for p in F if p not in LATE and not "2020" <= p[:4] <= "2023"]
full = lambda c: [n for n in c if len(has(counted, n)) == len(counted)]
hardA = min(full(NOVW), key=lambda n: avg(counted, n)); hardB = min(full(NOVW + WITH), key=lambda n: avg(counted, n))
gq = has(counted, "guidance"); COMB = bool(gq) and avg(gq, "guidance") < avg(gq, hardB)
for p in F: F[p]["f"]["COMBINED"] = F[p]["f"]["guidance"] if COMB and "guidance" in F[p]["f"] else F[p]["f"].get(hardB, F[p]["f"]["last_quarter"])
def table(name, ps, short=False):
    if not ps: return
    print(f"\n== {name}: {len(ps)} quarters, {ps[0]} to {ps[-1]}; average yardstick EUR {sum(F[p]['y'] for p in ps) / len(ps):.0f}m")
    for n in ([ "MAIN", hardA, hardB] if short else ALL):
        ok = has(ps, n)
        if ok: print(f"  {n:22s} n={len(ok):2d}  scaled miss {avg(ok, n):6.1f}%  EUR {avg(ok, n, e):6.0f}m  percent miss: average {avg(ok, n, pct):7.1f}%, middle {st.median(pct(p, n) for p in ok):6.1f}%"
                     + ("" if n == "MAIN" else f"   MAIN there {avg(ok, 'MAIN'):5.1f}%, won {sum(won(p, 'MAIN', n) for p in ok)} of {len(ok)}"))
def verdict(v, r, ps=None):
    ps = has(has(ps or counted, v), r); l8 = ps[-8:]; w, w8 = (sum(won(p, v, r) for p in x) for x in (ps, l8)); a, b, a8, b8 = avg(ps, v), avg(ps, r), avg(l8, v), avg(l8, r)
    bar = "too few quarters" if len(ps) < 12 else "worth building" if w >= .7 * len(ps) and w8 >= 5 and a < b else "build with caution" if a <= .9 * b and w >= .5 * len(ps) else "skip"
    return f"{v} against {r}: won {w} of {len(ps)}, {a:.1f}% v {b:.1f}%; last 8: {w8} of {len(l8)}, {a8:.1f}% v {b8:.1f}% -> {bar}"
if __name__ == "__main__":
    print(f"{len(counted)} counted quarters: {' '.join(counted)}\nhardest without Volkswagen's result: {hardA}\nhardest of all: {hardB}\nguidance on its {len(gq)} counted quarters better than {hardB}: {COMB}\n")
    for v in OURS:
        for r in (hardA, hardB, "COMBINED"): print(verdict(v, r))
    print("\nquarter  VW report   PSE report lead share  charge yardstick reported " + " ".join(f"{n[:11]:>11s}" for n in ALL))
    with open("periods.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["period", "counted", "vw_report", "pse_report", "lead_days", "capital_share", "vw_result", "goodwill", "last_charge", "yardstick", "reported"] + ALL)
        for p, x in F.items():
            print(p, "*" if p in counted else " ", x["fd"], REL[p], f"{x['lead']:3d} {x['share'] * 100:5.2f} {x['charge']:7.0f} {x['y']:8.0f} {A[p]:9.0f}", " ".join(f"{x['f'][n]:11.0f}" if n in x["f"] else " " * 11 for n in ALL))
            w.writerow([p, int(p in counted), x["fd"], REL[p], x["lead"], round(x["share"], 4), round(P[p]), round(G[p]), round(x["charge"], 1), round(x["y"], 1), round(A[p], 1)] + [round(x["f"][n], 1) if n in x["f"] else "" for n in ALL])
    table("COUNTED", counted); table("last 8", counted[-8:]); table("2020 to 2023", [p for p in F if "2020" <= p[:4] <= "2023"]); table("2018, later-printed Volkswagen figures", [p for p in F if p in LATE])
    table("guidance quarters that are Q4 (pinned)", [p for p in gq if p[5] == "4"]); table("all", list(F), True)
    table("2019", [p for p in counted if p < "2020"], True); table("2024 on", [p for p in counted if p > "2020"], True)
    table("without Q3 2025 and Q3 2026", [p for p in counted if p not in ("2025Q3", "2026Q3")], True)
    table("without nine-month sums seen", [p for p in counted if not (p[:4] in ("2025", "2026") and p[5] != "4")], True)
    table("small figures (under half the yardstick)", [p for p in counted if abs(A[p]) < F[p]["y"] / 2], True)
    for k in "1234": table(f"quarter {k}", [p for p in counted if p[5] == k], True)
    print("\nleave one out:")
    for x in counted: print("  without", x, verdict("MAIN", "COMBINED" if COMB else hardB, [p for p in counted if p != x]))
    random.seed(1); r = "COMBINED" if COMB else hardB
    print("with EUR 25m random error: middle number of wins", st.median(sum(won(p, "MAIN", r, random.gauss(0, 25)) for p in counted) for _ in range(4000)), "of", len(counted))
