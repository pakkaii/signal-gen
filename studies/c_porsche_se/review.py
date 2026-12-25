"""Independent review of the Porsche SE study: own rebuild from the input tables (score.py is not imported), source checks, verdict each way, yardsticks, the shorter sum.
review.py > out_review.txt   Needs the tables in this folder and the report texts in data/txt (local only)."""
import csv, datetime as dt, json, re, statistics as st
from pathlib import Path
H = Path(__file__).resolve().parent
rd = lambda f: list(csv.DictReader(open(H / f, encoding="utf-8")))
D = dt.date.fromisoformat
ps, vw, gd = {r["period"]: r for r in rd("pse.csv")}, {r["period"]: r for r in rd("vw.csv")}, rd("guidance.csv")
def step(p, n):
    y, q = int(p[:4]), int(p[5]); k = y * 4 + q - 1 + n; return f"{k // 4}Q{k % 4 + 1}"
def single(t, col):
    o = {}
    for p, r in t.items():
        if r[col] == "": continue
        if p[5] == "1": o[p] = float(r[col])
        elif step(p, -1) in t and t[step(p, -1)][col] != "": o[p] = float(r[col]) - float(t[step(p, -1)][col])
    return o
A, GR, P, G = single(ps, "vw_at_equity_ytd"), single(ps, "group_result_ytd"), single(vw, "attributable_ytd"), single(vw, "goodwill_ytd")
rel, vrel = {p: D(r["release_date"]) for p, r in ps.items()}, {p: D(r["release_date"]) for p, r in vw.items()}
def share(d): return max((D(r["release_date"]), float(r["capital_share_pct"])) for r in ps.values() if r["capital_share_pct"] and D(r["release_date"]) < d)[1] / 100
def charge(q, g=True): return share(vrel[q]) * (P[q] + (G[q] if g else 0)) - A[q]
def forecasts(p):
    d, L, Y = vrel[p], step(p, -1), step(p, -4); assert rel[L] <= d < rel[p], p
    s, N = share(d), P[p] + G[p]; prior4 = [step(p, -i) for i in (1, 2, 3, 4)]
    f = {"MAIN": s * N - charge(L), "S2": s * P[p] - charge(L, False), "share_only": s * P[p], "share_only_goodwill": s * N,
         "plain_ratio": A[L] / P[L] * P[p], "plain_ratio_goodwill": A[L] / (P[L] + G[L]) * N, "last_quarter": A[L], "year_ago": A[Y]}
    if all(q in P for q in prior4): f["S1"] = s * N - st.fmean(charge(q) for q in prior4)
    b = A.get(step(L, -4))
    if b is not None: f["year_ago_x_growth"] = A[Y] * A[L] / b if A[L] > 0 and b > 0 else A[Y] + A[L] - b
    if step(p, -8) in A: f["avg_two_years"] = (A[Y] + A[step(p, -8)]) / 2
    g = [r for r in gd if r["year"] == p[:4] and D(r["printed"]) < d]
    if g and (g := max(g, key=lambda r: r["printed"]))["low"]:
        k = int(p[5]); mid = (float(g["low"]) + float(g["high"])) / 2
        f["guidance"] = (mid - sum(GR[f"{p[:4]}Q{j}"] for j in range(1, k))) / (5 - k) - (GR[L] - A[L])
    past = [charge(q) for q in P if q < p and rel[q] <= d]          # added after the fact, from here on
    f["x_minus_median_charge"] = s * N - st.median(past)
    f["x_average_of_main_and_short"] = (f["MAIN"] + f["share_only_goodwill"]) / 2
    f["x_minus_capped_charge"] = s * N - max(0, min(31, charge(L)))
    y = [abs(A[q]) for q in prior4]
    return f, st.fmean(y)
Q = [p for p in P if p > "2018Q1"]; F, Y = {}, {}
for p in Q: F[p], Y[p] = forecasts(p)
C = [p for p in Q if vw[p]["kind"] == "first print" and not "2020" <= p[:4] <= "2023"]
NO = ["last_quarter", "year_ago", "year_ago_x_growth", "avg_two_years", "guidance"]; WI = ["plain_ratio", "plain_ratio_goodwill", "share_only", "share_only_goodwill"]
err = lambda p, n: abs(F[p][n] - A[p])
def mean(ps_, n, Yd=None): return st.fmean(err(p, n) / (Yd or Y)[p] for p in ps_) * 100
def rule(a, b, X=C, Yd=None):
    X = [p for p in X if a in F[p] and b in F[p]]; w = [err(p, a) < err(p, b) for p in X]; l = X[-8:]
    ma, mb, w8 = mean(X, a, Yd), mean(X, b, Yd), sum(w[-8:])
    v = "too few" if len(X) < 12 else "worth building" if sum(w) >= .7 * len(X) and w8 >= 5 and ma < mb else "caution" if ma <= .9 * mb and 2 * sum(w) >= len(X) else "skip"
    return f"won {sum(w):2d} of {len(X)}, {ma:6.1f}% v {mb:6.1f}%; last 8: {w8} of {len(l)}, {mean(l, a, Yd):5.1f}% v {mean(l, b, Yd):5.1f}% -> {v}"
if __name__ == "__main__":
    print("1. REBUILD"); bad = n = 0
    for r in rd("periods.csv"):
        p = r["period"]
        for k in ["MAIN", "S1", "S2"] + NO + WI:
            mine = F[p].get(k); n += 1
            if (r[k] == "") != (mine is None) or (mine is not None and abs(float(r[k]) - mine) > .051): bad += 1; print("differs", p, k, r[k], mine)
        for k, m in (("reported", A[p]), ("yardstick", Y[p]), ("last_charge", charge(step(p, -1))), ("lead_days", (rel[p] - vrel[p]).days), ("counted", int(p in C))):
            n += 1
            if abs(float(r[k]) - m) > .051: bad += 1; print("differs", p, k, r[k], m)
    print(f"{n} values compared with periods.csv, {bad} differ; {len(Q)} quarters, {len(C)} counted")
    txt = (H / "out_first.txt").read_text(encoding="utf-8"); sec = {"COUNTED": C, "last 8": C[-8:], "2020 to 2023": [p for p in Q if "2020" <= p[:4] <= "2023"], "all": Q}
    m2 = d2 = 0
    for name, X in sec.items():
        body = txt.split(f"\n== {name}: ")[1].split("\n\n")[0]
        for k, c, ms, eu in re.findall(r"^  (\S+)\s+n=\s*(\d+)\s+scaled miss\s+([\d.]+)%\s+EUR\s+(\d+)m", body, re.M):
            ok = [p for p in X if k in F[p]]; m2 += 1
            if len(ok) != int(c) or abs(mean(ok, k) - float(ms)) > .051 or abs(st.fmean(err(p, k) for p in ok) - float(eu)) > .51: d2 += 1; print("summary differs", name, k)
    print(f"{m2} summary lines of out_first.txt compared, {d2} differ")
    for title, X in (("all 34", Q), ("counted 15", C), ("2020 to 2023", sec["2020 to 2023"])):
        print(f"MAIN, {title}:")
        for r in NO + WI: print(f"   v {r:22s}", rule("MAIN", r, X))
    print("\n2. SOURCES. Porsche SE's own reports (local text)")
    for p, pat, want in [("2019Q1", r"allocations of minus €16 million", "-16"), ("2019Q2", r"accounting of €2,149 million", "2,149 in the text, table says 2,150"), ("2019Q3", r"allocations of minus €71 million", "-71"), ("2019Q4", r"purchase price allocations 4,172", "4,172"),
        ("2018Q4", r"subscribed capital: 30\.87", "30.87"), ("2019Q4", r"subscribed capital: 31\.3 ", "31.3"), ("2025Q4", r"capital share in Volkswagen AG amounts to 31\.9", "31.9")] + [(q, rf"thereof Volkswagen AG {int(ps[q]['vw_at_equity_ytd']):,}(?= )", ps[q]["vw_at_equity_ytd"]) for q in ps if q >= "2023Q4" and q != "2025Q3"] + \
        [("2025Q3", r"equity of €1,723 million", "1723"), ("2025Q3", r"€2\.0 billion net of non-controlling", "goodwill net 2.0bn, study 2,036"), ("2026Q3", r"of €4\.8 billion on the", "goodwill net 4.8bn, study 4,826")]:
        t = (H / "data/txt" / f"{p}.txt").read_text(encoding="utf-8"); print("  ", p, want, "found" if re.search(pat, t) else "NOT FOUND BY THIS PATTERN")
    mine = {"2018Q3": 9118, "2018Q4": 11827, "2019Q3": 10664, "2019Q4": 13346, "2020Q4": 8334, "2021Q4": 14843, "2022Q4": 14867, "2023Q1": 4209, "2023Q4": 16013, "2024Q1": 3266, "2024Q4": 10721, "2025Q1": 1831, "2025Q2": 4005, "2025Q3": 3523, "2025Q4": 6673, "2026Q2": 2574, "2026Q3": -2074}
    print("   Volkswagen, year to date, typed by me from its reports on Quartr:", sum(float(vw[p]["attributable_ytd"]) == v for p, v in mine.items()), "of", len(mine), "equal")
    print("   Volkswagen, single quarters printed: Q3 2026", P["2026Q3"] == -4648, " Q3 2025", P["2025Q3"] == -482, " Q3 2019", P["2019Q3"] == 3789, " Q2 2026", P["2026Q2"] == 1284)
    pr = {"2026Q2": 820, "2026Q3": 884, "2025Q4": 2711, "2024Q4": 3424, "2023Q4": 5111, "2025Q3": 1725, "2025Q2": 1277}
    print("   Porsche SE's printed share of Volkswagen's result before its own effects, against share x (profit + goodwill), year to date:")
    for p, v in pr.items(): c = share(vrel[p]) * (float(vw[p]["attributable_ytd"]) + float(vw[p]["goodwill_ytd"])); print(f"      {p} printed {v}, our sum {c:.0f}, gap {v - c:+.0f}")
    print("\n3. VERDICT EACH WAY (hardest = smallest average miss among the rivals left in)")
    for t, S in (("all rivals, as frozen", NO + WI), ("without the shorter sum", NO + WI[:3]), ("without both goodwill rivals", NO + ["plain_ratio", "share_only"]), ("the task's own list (plain ratio kept)", NO + ["plain_ratio"]), ("only rivals that ignore Volkswagen", NO)):
        h = min(S, key=lambda n: mean(C, n)); print(f"   {t}: hardest {h}: {rule('MAIN', h)}")
    print("\n4. THE SHORTER SUM AS A FORECAST (after the fact)")
    for r in NO + WI[:3] + ["MAIN", "S1", "x_minus_median_charge", "x_minus_capped_charge", "x_average_of_main_and_short"]: print(f"   v {r:28s}", rule("share_only_goodwill", r))
    for t, X in (("all 34", Q), ("2020 to 2023", sec["2020 to 2023"]), ("2024 on", C[4:])): print(f"   v MAIN, {t}:", rule("share_only_goodwill", "MAIN", X), "| v median charge:", rule("share_only_goodwill", "x_minus_median_charge", X))
    print("   the MAIN formula with the middle of all past charges, against the shorter sum:", rule("x_minus_median_charge", "share_only_goodwill"))
    e = {p: F[p]["share_only_goodwill"] - A[p] for p in Q}
    print("   shorter sum less reported, every quarter:", " ".join(f"{p}:{v:+.0f}" for p, v in e.items())); print(f"   too high in {sum(v > 0 for v in e.values())} of {len(e)}, counted {sum(e[p] > 0 for p in C)} of {len(C)}, last 8 {sum(e[p] > 0 for p in C[-8:])} of 8; middle {st.median(e.values()):.0f}")
    print("   counted quarters missed by over EUR 40m:", [p for p in C if abs(e[p]) > 40]); X = [p for p in C if p not in ("2025Q3", "2026Q3")]
    print("   without the two goodwill quarters v plain_ratio_goodwill:", rule("share_only_goodwill", "plain_ratio_goodwill", X))
    fl = [(p, rule("share_only_goodwill", "plain_ratio_goodwill", [q for q in C if q != p]).split("-> ")[1]) for p in C]; print("   leave one out v plain_ratio_goodwill:", {v: [p for p, w in fl if w == v] for v in {w for _, w in fl}})
    print("\n5. YARDSTICKS for the miss: MAIN v shorter sum | MAIN v last quarter")
    mid = st.fmean(abs(A[p]) for p in C)
    yd = {"four quarters before (frozen)": Y, "plain euros (one fixed size)": {p: mid for p in Q}, "eight quarters before": {p: st.fmean(abs(A[step(p, -i)]) for i in range(1, 9) if step(p, -i) in A) for p in Q},
          "same quarter a year ago": {p: abs(A[step(p, -4)]) for p in Q}, "size of our own sum, at least EUR 100m": {p: max(100, abs(F[p]["share_only_goodwill"])) for p in Q}, "reported figure, at least EUR 100m": {p: max(100, abs(A[p])) for p in Q}, "Volkswagen's usual share of profit (4 quarters before)": {p: st.fmean(share(vrel[p]) * abs(P[step(p, -i)] + G[step(p, -i)]) for i in range(1, 5) if step(p, -i) in P) for p in Q}}
    for t, y in yd.items(): h = min(NO + WI, key=lambda n: mean(C, n, y)); print(f"   {t}: hardest {h}\n      {rule('MAIN', 'share_only_goodwill', C, y)}\n      {rule('MAIN', 'last_quarter', C, y)}")
    print("   middle scaled miss (counted):", {n: round(st.median(err(p, n) / Y[p] * 100 for p in C), 1) for n in ("MAIN", "S1", "share_only_goodwill", "plain_ratio_goodwill", "last_quarter")}); print("   yardstick range, counted:", round(min(Y[p] for p in C)), "to", round(max(Y[p] for p in C)))
    print("\n6. OTHER CHECKS"); ch = {p: round(charge(p)) for p in P}; print("   charges:", ch)
    print("   charges outside EUR 5m to 31m, from Q4 2023:", {p: v for p, v in ch.items() if p >= "2023Q4" and not 5 <= v <= 31}, "of", sum(p >= "2023Q4" for p in ch))
    t = (H / "results.md").read_text(encoding="utf-8"); print("   words in results.md:", len(t.split()), "in all,", len(" ".join(l for l in t.split("\n") if not l.startswith("|")).split()), "outside tables")
    print("   for the next forecast: charge of Q3 2026", round(charge("2026Q3"), 1), "| charge of Q2 2026", round(charge("2026Q2"), 1), "| last printed share", share(D("2027-03-09")))
    print("   middle lead", st.median((rel[p] - vrel[p]).days for p in C), "days")
