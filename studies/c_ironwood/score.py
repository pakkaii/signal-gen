"""Scores the frozen rules once. Inputs: ironwood.csv (Ironwood's first prints), partner.csv (US Linzess sales printed by Allergan or AbbVie), guidance.csv.
Everything Ironwood printed for a quarter is known at the next quarter's cut-off (the partner's results day)."""
import csv, datetime as dt, pathlib, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
rd = lambda n: list(csv.DictReader(open(H / "data" / n, encoding="utf-8")))     # tables stay local (amendment 1)
FULL = "--full" in sys.argv
num = lambda x: float(x) if x not in ("", None) else None
IW = {r["quarter"]: r for r in rd("ironwood.csv")}; PA = {r["quarter"]: r for r in rd("partner.csv")}
col = lambda c: {q: num(r[c]) for q, r in IW.items() if num(r[c]) is not None}
COLL, TOT, SAL, OFF, OFS = (col(c) for c in ("collab_musd", "total_revenue_musd", "linzess_us_sales_musd", "earlier_period_correction_musd", "earlier_period_sales_correction_musd"))
S = {q: num(r["linzess_us_sales_musd"]) for q, r in PA.items()}; CUT = {q: r["release_date"] for q, r in PA.items()}; REL = {q: r["release_date"] for q, r in IW.items()}
GUIDE = rd("guidance.csv")
QS = [f"{y}Q{k}" for y in range(2013, 2028) for k in (1, 2, 3, 4)]
def back(q, k=1): return QS[QS.index(q) - k]
mean = lambda v: sum(v) / len(v)
DAYS = lambda a, b: (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
def guided(q, kind):                                  # newest yearly guidance dated before the cut-off: {low, mid, high} in $m, or None
    g = [r for r in GUIDE if r["year"] == q[:4] and r["given_on"] < CUT[q] and num(r[kind + "_low"]) is not None]
    if not g: return None
    r = max(g, key=lambda r: r["given_on"]); lo, hi = num(r[kind + "_low"]), num(r[kind + "_high"]); return {"lo": lo, "mid": (lo + hi) / 2, "hi": hi}
def forecasts(q, X):
    """X = reported figure by quarter (collaboration income, or total revenue)."""
    f = {}; l, y = back(q), back(q, 4); c = lambda x: X[x] - (OFF.get(x) or 0); sc = lambda x: SAL[x] - (OFS.get(x) or 0)      # c, sc: without quantified corrections of earlier periods
    w = lambda x: c(x) - .5 * sc(x)                   # Ironwood's own selling costs paid back, less half the brand's costs
    f["MAIN"] = .5 * S[q] + w(l)
    f["S1"] = .5 * S[q] + mean([w(back(q, k)) for k in (1, 2, 3, 4)]); f["S2"] = .5 * S[q] + w(y)
    bal = sum(OFF.get(x) or 0 for x in QS if "2024Q1" <= x < q)     # Ironwood's own rebate estimate less AbbVie's, booked so far; it turns round when AbbVie books it
    f["S3"] = f["MAIN"] - bal
    # ---- grade A: nothing from the partner's new sales figure
    A = {}
    for t, v, add in (("r", lambda x: X[x], 0), ("c", c, 0), ("b", c, -bal)):    # r: history as printed; c: the table's correction line taken out; b: and the open balance of corrections turned round
        av = lambda n: mean([v(back(q, k)) for k in range(1, n + 1) if back(q, k) in X])
        L, Y = v(l), v(y); B = {"last": L, "year_ago": Y, "avg3": av(3), "avg4": av(4), "avg6": av(6), "avg8": av(8)}
        if back(q, 5) in X: B["ya_x_growth"] = Y * L / v(back(q, 5))
        B["ya_x_growth4"] = Y * av(4) / mean([v(back(q, k)) for k in (5, 6, 7, 8)])
        B["ya_plus_change"] = Y + L - v(back(q, 5)) if back(q, 5) in X else Y
        if back(q, 8) in X: B["avg_ya2"] = (Y + v(back(q, 8))) / 2
        for a in ("last", "avg3", "avg4", "avg6", "avg8", "ya_x_growth", "avg_ya2"):
            if a in B: B["half_ya_" + a] = (Y + B[a]) / 2
        if "ya_x_growth" in B: B["half_last_growth"] = (L + B["ya_x_growth"]) / 2
        A.update({k + "_" + t: z + add for k, z in B.items()})
    # sales guessed without the signal, then the contract sum
    sg = {"ya": sc(y), "avg4": mean([sc(back(q, k)) for k in (1, 2, 3, 4)]), "avg8": mean([sc(back(q, k)) for k in range(1, 9)]), "season": sc(y) * sc(l) / sc(back(q, 5)),
          "ya_x_g4": sc(y) * sum(sc(back(q, k)) for k in (1, 2, 3, 4)) / sum(sc(back(q, k)) for k in (5, 6, 7, 8))}
    sg["half_ya_last"] = (sc(y) + sc(l)) / 2; sg["half_season_last"] = (sg["season"] + sc(l)) / 2
    for k, z in sg.items(): A["sum_sales_" + k] = .5 * z + w(l); A["sum4_sales_" + k] = .5 * z + mean([w(back(q, j)) for j in (1, 2, 3, 4)])
    # company guidance; where none is in print the row falls back on the last quarter (…|last) or the average of four (…|avg4)
    k = int(q[-1]); done = [f"{q[:4]}Q{j}" for j in range(1, k)]; ly = [f"{int(q[:4]) - 1}Q{j}" for j in (1, 2, 3, 4)]
    gr, gs = guided(q, "revenue"), guided(q, "sales"); G = {}
    other = (TOT[l] - COLL[l]) if X is not TOT else 0; oth_y = (TOT[y] - COLL[y]) if X is not TOT else 0
    for e in ("lo", "mid", "hi"):
        R = {}
        if gr:
            Yr = gr[e]; yt = sum(TOT[x] for x in done); T = lambda x: TOT[x] - (OFF.get(x) or 0)
            R["even"] = (Yr - yt) / (5 - k) - other; R["pattern"] = (Yr - yt) * T(ly[k - 1]) / sum(T(x) for x in ly[k - 1:]) - other
            R["quarter"] = Yr / 4 - other; R["share"] = Yr * T(ly[k - 1]) / sum(T(x) for x in ly) - other; R["even_oy"] = R["even"] + other - oth_y
        if gs:
            Ys = gs[e]; ys = sum(SAL[x] for x in done)
            for n, z in (("s_even", (Ys - ys) / (5 - k)), ("s_pattern", (Ys - ys) * sc(ly[k - 1]) / sum(sc(x) for x in ly[k - 1:])), ("s_share", Ys * sc(ly[k - 1]) / sum(sc(x) for x in ly))): R[n] = .5 * z + w(l)
        for n in ("even", "pattern", "quarter", "share", "even_oy", "s_even", "s_pattern", "s_share"):
            for fb in ("last", "avg4", "sum_sales_season"):
                b = A[fb + "_c"] if fb + "_c" in A else A[fb]; g = R.get(n); G[f"guide_{n}_{e}|{fb}"] = g if g is not None else b
            for a in ("last", "avg3", "avg4", "avg6", "avg8", "year_ago"):
                b = A[a + "_c"]; g = R.get(n); G[f"half_guide_{n}_{e}_{a}"] = (g + b) / 2 if g is not None else b
    A.update(G); f.update({"A " + k: z for k, z in A.items()})
    # ---- grade B: uses the new sales figure, a step taken out
    f["B last rate x sales"] = S[q] * c(l) / sc(l); f["B average rate of four x sales"] = S[q] * mean([c(back(q, j)) for j in (1, 2, 3, 4)]) / mean([sc(back(q, j)) for j in (1, 2, 3, 4)])
    f["B year-ago rate x sales"] = S[q] * c(y) / sc(y); f["B half the sales"] = .5 * S[q]; f["B corrections left in"] = .5 * S[q] + X[l] - .5 * SAL[l]
    f["B half last rate, half main"] = (f["MAIN"] + f["B last rate x sales"]) / 2
    return f
def run(X, title):
    print("\n" + "#" * 8, title)
    ALL = [q for q in QS if q in X and q in S and S[q] is not None and q in CUT]
    lead = {q: DAYS(CUT[q], REL[q]) for q in ALL}; print("partner not at least one day earlier, not scored:", ", ".join(f"{q} ({lead[q]})" for q in ALL if lead[q] < 1) or "none")
    ALL = [q for q in ALL if lead[q] >= 1]; OUT = lambda q: not 2020 <= int(q[:4]) <= 2023
    CNT = [q for q in ALL if OUT(q) and lead[q] >= 5]; SHORT = [q for q in ALL if OUT(q)]; F = {q: forecasts(q, X) for q in ALL}
    names = [n for n in F[ALL[0]] if all(n in F[q] for q in ALL)]; drop = [n for n in F[CNT[-1]] if n not in names]; print("rivals without enough history somewhere:", drop or "none")
    pct = lambda m, hs: 100 * mean([abs(F[h][m] / X[h] - 1) for h in hs]); usd = lambda m, hs: mean([abs(F[h][m] - X[h]) for h in hs]); shr = lambda m, hs: 100 * usd(m, hs) / mean([X[h] for h in hs])
    win = lambda m, r, hs: sum(abs(F[h][m] - X[h]) < abs(F[h][r] - X[h]) for h in hs)
    GA = [n for n in names if n[:2] == "A "]; GB = [n for n in names if n[:2] == "B "]
    def grade(m, r, hs, ms, flip=0):
        w, l8 = win(m, r, hs) - flip, win(m, r, hs[-8:]) - flip; mm, mr = ms(m, hs), ms(r, hs)
        g = "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) and l8 >= 5 and mm < mr else "build with caution" if mm <= .9 * mr and w >= .5 * len(hs) else "skip"
        return f"{g} ({w}/{len(hs)}, last 8 {l8}, miss {mm:.2f} against {mr:.2f})"
    L8 = CNT[-8:]; print(f"counted {len(CNT)}: {' '.join(CNT)}; with short leads {len(SHORT)}; all {len(ALL)}; lead {min(lead[q] for q in CNT)} to {max(lead[q] for q in CNT)}, middle {st.median(lead[q] for q in CNT)}")
    hs = {"own": min(GA, key=lambda n: pct(n, CNT)), "avg": min(GA, key=lambda n: shr(n, CNT))}; h = hs["own"]
    print(f"hardest A by miss as a share of the quarter itself: {hs['own']}; as a share of the average quarter: {hs['avg']}")
    print("quarter  miss% of ours   miss% of the hardest A   lead" if not FULL else "quarter  reported  forecast  miss%   hardest A  miss%   sales  lead")
    for q in ALL: print(f"{q}{' ' if q in CNT else '*'} {100*(F[q]['MAIN']/X[q]-1):+7.1f} {100*(F[q][h]/X[q]-1):+7.1f} {lead[q]:4d}" if not FULL else f"{q}{' ' if q in CNT else '*'} {X[q]:8.1f} {F[q]['MAIN']:9.1f} {100*(F[q]['MAIN']/X[q]-1):+7.1f} {F[q][h]:9.1f} {100*(F[q][h]/X[q]-1):+7.1f} {S[q]:8.1f} {lead[q]:4d}")
    print("* not counted: 2020 to 2023, or a lead under five days")
    def line(n): print(f"{n:44s} {pct(n, CNT):6.2f} {pct(n, L8):6.2f} {pct(n, ALL):6.2f} | {shr(n, CNT):6.2f} {shr(n, L8):6.2f} | {usd(n, CNT):6.2f} |" + ("" if n == "MAIN" else f" {win('MAIN', n, CNT):2d}/{len(CNT)} {win('MAIN', n, L8)}/8 {win('MAIN', n, ALL)}/{len(ALL)}"))
    print(f"{'forecast':44s} own% cnt / last 8 / all | avg% cnt / last 8 | $m | wins of MAIN counted, last 8, all")
    for n in ["MAIN", "S1", "S2", "S3"] + GB: line(n)
    plain = ["A " + k for k in ("last_r", "year_ago_r", "avg4_r", "avg8_r", "ya_x_growth_r", "sum_sales_season", "guide_even_mid|last", "guide_s_even_mid|last")]
    print("-- plain rivals"); [line(n) for n in plain if n in names]; print("-- twelve hardest A"); [line(n) for n in sorted(GA, key=lambda n: pct(n, CNT))[:12]]; print("-- six hardest by the other measure"); [line(n) for n in sorted(GA, key=lambda n: shr(n, CNT))[:6]]
    print("rivals of A named:", len(GA), "| fewest wins against any of them:", min((win("MAIN", n, CNT), n) for n in GA))
    for t, ms, r in (("own quarter", pct, hs["own"]), ("average quarter", shr, hs["avg"])):
        print(f"GRADE A ({t}) against {r}: {grade('MAIN', r, CNT, ms)}\n   one win flipped: {grade('MAIN', r, CNT, ms, 1)}")
        b = min(GB, key=lambda n: ms(n, CNT)); print(f"GRADE B ({t}) against {b}: {grade('MAIN', b, CNT, ms)}; that shorter form against A: {grade(b, r, CNT, ms)}")
        for n in ("S1", "S2", "S3"): print(f"   side version {n}: {grade(n, r, CNT, ms)}")
    print("leave one out, hardest picked again:"); 
    for x in CNT:
        c = [z for z in CNT if z != x]; a = min(GA, key=lambda n: pct(n, c)); print("  without", x, a, grade("MAIN", a, c, pct))
    for t, c in (("with leads of 1 to 4 days too", SHORT), ("without quarters holding a correction of an earlier period", [q for q in CNT if not OFF.get(q)]), ("without 2016Q4 and 2018Q3 (sales read in a later release)", [q for q in CNT if q not in ("2016Q4", "2018Q3")]), ("2024 on", [q for q in CNT if q > "2023"]), ("2016 to 2018", [q for q in CNT if q < "2020"])):
        a = min(GA, key=lambda n: pct(n, c)); print(f"{t}: {a} {grade('MAIN', a, c, pct)}; against the counted hardest {grade('MAIN', h, c, pct)}")
    d = [q for q in CNT if X[q] != X[back(q)]]; print("right about up or down on last quarter:", sum((F[q]["MAIN"] > X[back(q)]) == (X[q] > X[back(q)]) for q in d), "of", len(d), "; hardest A", sum((F[q][h] > X[back(q)]) == (X[q] > X[back(q)]) for q in d))
if __name__ == "__main__":
    run(COLL, "collaboration income from Linzess in the US (the verdict)"); run(TOT, "total revenue (second line, for information)")
