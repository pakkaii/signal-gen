"""Scores the frozen rules once. Inputs: revenue.csv (Agenus), gsk.csv (sales printed in each GSK release, million pounds), outlook.csv (GSK outlooks), fx.csv (quarter-average dollars per pound, from ECB daily rates)."""
import csv, datetime as dt, pathlib, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
num = lambda x: float(x) if x not in ("", None) else None
mean = lambda v: sum(v) / len(v)
RR = rd("revenue.csv"); R = {r["quarter"]: float(r["royalty_musd"]) for r in RR}; REL = {r["quarter"]: r["release_date"] for r in RR}
TOT = {r["quarter"]: num(r["total_revenue_musd"]) for r in RR}; MS = {r["quarter"]: num(r["milestone_musd"]) or 0 for r in RR}
G = {r["quarter"]: r for r in rd("gsk.csv")}; FX = {r["quarter"]: float(r["usd_per_gbp"]) for r in rd("fx.csv")}
SH = {q: num(r["shingrix_q"]) for q, r in G.items()}; AR = {q: num(r["arexvy_q"]) or 0 for q, r in G.items()}
YTD = {q: num(r["shingrix_ytd"]) for q, r in G.items()}; GREL = {q: r["release_date"] for q, r in G.items()}
OUT = rd("outlook.csv")                     # kind (vaccines_growth or shingrix_sales), year, low, high, given_on, source
QS = [f"{y}Q{k}" for y in range(2017, 2028) for k in (1, 2, 3, 4)]
def back(q, k=1): return QS[QS.index(q) - k]
SA = {q: SH[q] + AR[q] for q in SH if SH[q] is not None}                       # both vaccines, pounds
EV = {q: R[q] + MS.get(q, 0) for q in R}                                      # evened history: milestones put back, late 2023 levelled
if "2023Q3" in EV and "2023Q4" in EV: EV["2023Q3"] = EV["2023Q4"] = (EV["2023Q3"] + EV["2023Q4"]) / 2
def outlook(kind, q):
    g = sorted([o for o in OUT if o["kind"] == kind and o["year"] == q[:4] and o["given_on"] < GREL[q]], key=lambda o: o["given_on"])
    return (float(g[-1]["low"]) + float(g[-1]["high"])) / 2 if g else None
def simple(X, q):
    """The named simple forecasts on a history X. Anything without enough history (or with a nil quarter in it) equals last quarter."""
    v = lambda k: X.get(back(q, k)) or None
    l, y, y1 = v(1), v(4), v(5); f = {"1": l, "2": y or l}
    f["3"] = y * l / y1 if y and y1 else f["2"] if y else l
    s = [v(k) / v(k + 1) for k in (4, 8) if v(k) and v(k + 1)]; f["4"] = l * mean(s) if s else l
    f["5"] = (l + f["2"]) / 2; f["6"] = (l + f["3"]) / 2; f["7"] = (f["2"] + f["3"]) / 2
    n, o = [v(k) for k in (1, 2, 3, 4)], [v(k) for k in (5, 6, 7, 8)]
    f["8"] = y * sum(n) / sum(o) if all(n) and all(o) else f["3"]; f["9"] = mean([x for x in n if x])
    g = outlook("vaccines_growth", q); f["10"] = y * (1 + g / 100) if g is not None and y else f["3"]; f["11"] = (f["1"] + f["10"]) / 2
    return f
def forecasts(q):
    f = {}; l, y = back(q), back(q, 4); s = SA[q]; C = lambda p, a=q: .02 * p * FX[a]
    f["MAIN"] = C(s)
    def ratio(x): return R[x] / C(SA[x], x) if x in SA and R.get(x) else None
    r1 = ratio(l); rs = [v for v in (ratio(back(q, k)) for k in (1, 2, 3, 4)) if v]
    f["S1"] = f["MAIN"] * (r1 or 1); f["S2"] = f["MAIN"] * (mean(rs) if rs else 1); f["S3"] = f["MAIN"] * (st.median(rs) if rs else 1)
    P = {x: R[x] / FX[x] for x in R}; PE = {x: EV[x] / FX[x] for x in EV}
    for tag, X, m in (("", R, 1), ("c", P, FX[q]), ("e", EV, 1), ("ce", PE, FX[q])):
        for k, v in simple(X, q).items(): f["A" + k + tag] = v * m
    k = int(q[-1]); o = outlook("shingrix_sales", q)
    done = YTD[q] - SH[q]                                                     # GSK's sales of the earlier quarters of the year
    f["A12"] = C((o - done) / (5 - k)) if o else f["A3"]; f["A13"] = C(o / 4) if o else f["A3"]
    # C: GSK's OLDER printed sales through the contract
    def grow(T):
        a, b, c = T.get(l), T.get(y), T.get(back(q, 5)); return b * a / c if a and b and c else a
    f["C1"] = C(SA[l]); f["C2"] = C(SA[y] if y in SA else SA[l]); f["C3"] = C(grow(SH) + (grow(AR) or 0))
    f["C4"] = (f["C1"] + f["C2"]) / 2; f["C5"] = (f["C1"] + f["C3"]) / 2; g = outlook("vaccines_growth", q)
    f["C6"] = f["C2"] * (1 + g / 100) if g is not None and y in SA else f["C3"]
    # B: this quarter's sales, with a piece taken out
    f["B1"] = C(SH[q]); f["B2"] = .02 * s * FX[l]; f["B3"] = R[l] * s / SA[l]
    ry = ratio(y); f["B4"] = f["MAIN"] * (ry or r1 or 1); f["B5"] = R[l] * SH[q] / SH[l] * FX[q] / FX[l]
    return f
SEEN = {"2018Q4": "year 2018 total seen", "2019Q2": "part of 2019 total seen", "2019Q3": "part of 2019 total seen"}
if __name__ == "__main__":
    ALL = [q for q in QS if "2018Q3" <= q <= "2026Q3" and q in R and q in SA]
    lead = {q: (dt.date.fromisoformat(REL[q]) - dt.date.fromisoformat(GREL[q])).days for q in ALL}
    print("not in inputs:", [q for q in QS if "2018Q3" <= q <= "2026Q3" and q not in ALL] or "none", "| GSK not earlier:", [q for q in ALL if lead[q] < 1] or "none"); ALL = [q for q in ALL if lead[q] >= 1]
    share = {q: R[q] / TOT[q] for q in ALL}; F = {q: forecasts(q) for q in ALL}
    out = {q: "2020 to 2023" for q in ALL if "2020" <= q[:4] <= "2023"}; out["2019Q4"] = "milestone taken out of the line"
    for q in ALL:
        if q not in out and share[q] < 1 / 3: out[q] = f"royalty only {100*share[q]:.0f}% of revenue"
    CNT = [q for q in ALL if q not in out]; L8 = CNT[-8:]
    miss = lambda m, hs: 100 * mean([abs(F[h][m] / R[h] - 1) for h in hs]); usd = lambda m, hs: mean([abs(F[h][m] - R[h]) for h in hs])
    win = lambda m, r, hs: sum(abs(F[h][m] - R[h]) < abs(F[h][r] - R[h]) for h in hs)
    names = list(F[ALL[0]]); Gp = {k: [n for n in names if n[0] == k] for k in "ABCS"}
    best = lambda X, hs: min(X, key=lambda n: miss(n, hs)); hA, hB, hC = (best(Gp[k], CNT) for k in "ABC")
    print(f"\nquarter  royalty  share  forecast  miss%   hardest A {hA}  miss%   Shingrix  Arexvy  $/GBP  GSK         Agenus     lead")
    for q in ALL: print(f"{q}{'*' if q in out else ' '} {R[q]:8.3f} {100*share[q]:4.0f}% {F[q]['MAIN']:8.3f} {100*(F[q]['MAIN']/R[q]-1):+7.1f} {F[q][hA]:12.3f} {100*(F[q][hA]/R[q]-1):+8.1f} {SH[q]:9.0f} {AR[q]:7.0f} {FX[q]:7.4f}  {GREL[q]}  {REL[q]} {lead[q]:3d}  {out.get(q, '')}")
    print(f"\ncounted {len(CNT)}, last 8 {L8[0]} to {L8[-1]}, all {len(ALL)}; lead {min(lead[q] for q in CNT)} to {max(lead[q] for q in CNT)} days, middle {st.median(lead[q] for q in CNT)}")
    print("forecast  miss% counted / last 8 / all    $m counted   main formula wins counted / last 8 / all")
    for n in names: print(f"{n:6s} {miss(n, CNT):8.2f} {miss(n, L8):6.2f} {miss(n, ALL):6.2f} {usd(n, CNT):10.3f}      " + ("" if n == "MAIN" else f"{win('MAIN', n, CNT):3d}/{len(CNT)} {win('MAIN', n, L8)}/{len(L8)} {win('MAIN', n, ALL)}/{len(ALL)}"))
    def grade(m, r, hs, flip=0):
        w, l8 = win(m, r, hs) - flip, win(m, r, hs[-8:]) - flip; mm, mr = miss(m, hs), miss(r, hs)
        g = "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) and l8 >= 5 and mm < mr else "build with caution" if mm <= .9 * mr and w >= .5 * len(hs) else "skip"
        return f"{g} ({w}/{len(hs)}, last 8 {l8}, miss {mm:.2f} against {mr:.2f})"
    print(f"\nGRADE A against {hA}: {grade('MAIN', hA, CNT)}\n  one win flipped: {grade('MAIN', hA, CNT, 1)}")
    AC = best(Gp["A"] + Gp["C"], CNT); print(f"stricter, A and C together, against {AC}: {grade('MAIN', AC, CNT)}\n  one win flipped: {grade('MAIN', AC, CNT, 1)}")
    print(f"GRADE B against {hB}: {grade('MAIN', hB, CNT)}\nbest shorter form {hB} against {hA}: {grade(hB, hA, CNT)}")
    for n in Gp["S"]: print(f"side version {n} against {hA}: {grade(n, hA, CNT)}")
    print("fewest wins against any rival of A:", min((win("MAIN", n, CNT), n) for n in Gp["A"]))
    print("\nreported / forecast:", ", ".join(f"{q} {R[q]/F[q]['MAIN']:.3f}" for q in ALL))
    if "2019Q4" in ALL: print("2019Q4 with the milestone put back: reported", round(R["2019Q4"] + MS["2019Q4"], 3), "forecast", round(F["2019Q4"]["MAIN"], 3), hA, round(F["2019Q4"][hA], 3))
    d = lambda m: sum((F[q][m] - R[back(q)]) * (R[q] - R[back(q)]) > 0 for q in CNT); print("right direction from last quarter: MAIN", d("MAIN"), hA, d(hA), "of", len(CNT))
    print("\nby calendar quarter (counted), miss main / A:"); [print("  Q" + k, f"{miss('MAIN', c):.2f} / {miss(hA, c):.2f}, wins {win('MAIN', hA, c)}/{len(c)}") for k in "1234" for c in [[q for q in CNT if q[-1] == k]] if c]
    print("\nleave one out (hardest of A picked again):")
    for h in CNT:
        c = [x for x in CNT if x != h]; a = best(Gp["A"], c); print("  without", h, a, grade("MAIN", a, c))
    def without(t, s):
        c = [h for h in CNT if h not in s]; a = best(Gp["A"], c); print(f"without {t}: {a}", grade("MAIN", a, c))
    print(); without("quarters whose yearly total was seen", SEEN); without("2024 (sales seen by an earlier agent)", {q for q in CNT if q[:4] == "2024"})
    without("both sets", set(SEEN) | {q for q in CNT if q[:4] == "2024"}); without("2018 and 2019", {q for q in CNT if q < "2020"}); without("2024Q1 and 2024Q4 (late-2023 jump in the rivals' history)", {"2024Q1", "2024Q4"})
    for x in ("2019Q4", "2019Q1"):
        if x in ALL and x in out: c = sorted(CNT + [x]); a = best(Gp["A"], c); print(f"with {x} counted: {a}", grade("MAIN", a, c))
