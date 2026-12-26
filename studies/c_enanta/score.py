"""Scores the frozen rules once. Inputs: revenue.csv (royalty by calendar quarter), abbvie.csv (sales printed in each release), outlook.csv."""
import csv, datetime as dt, pathlib, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
num = lambda x: float(x) if x not in ("", None) else None
RR = rd("revenue.csv"); R = {r["quarter"]: float(r["royalty_musd"]) for r in RR}; REL = {r["quarter"]: r["release_date"] for r in RR}
AB = {r["quarter"]: {k: (num(v) if k not in ("quarter", "release_date", "source") else v) for k, v in r.items()} for r in rd("abbvie.csv")}
QOUT = {r["year"]: float(r["musd"]) for r in rd("outlook.csv") if "Q" in r["year"]}                  # outlook for one quarter (amendment 1)
OUT = [dict(year=int(r["year"]), musd=float(r["musd"]), given=r["given_on"]) for r in rd("outlook.csv") if "Q" not in r["year"]]
QS = [f"{y}Q{k}" for y in range(2015, 2028) for k in (1, 2, 3, 4)]
def back(q, k=1): return QS[QS.index(q) - k]
def inyear(q): return [f"{q[:4]}Q{k}" for k in range(1, int(q[-1]))]          # earlier quarters of the same calendar year
STEPS = [(500, .10), (750, .12), (1000, .14), (2500, .17), (float("inf"), .20)]
def steps(half):
    t = lo = 0
    for hi, r in STEPS:
        t += max(0, min(half, hi) - lo) * r; lo = hi
    return t
def inv(roy):                                                                  # half-sales that give this royalty
    lo = 0
    for hi, r in STEPS:
        if roy <= (hi - lo) * r: return lo + roy / r
        roy -= (hi - lo) * r; lo = hi
def contract(sales, before): return steps(.5 * (before + sales)) - steps(.5 * before)
def S(q):                                                                      # printed sales; else the year-ago column of the next year's release
    if q in AB and AB[q]["mavyret_q"] is not None: return AB[q]["mavyret_q"]
    n = QS[QS.index(q) + 4]
    return AB[n]["mavyret_q_yearago"] if n in AB else None
def before(q): return AB[q]["mavyret_ytd"] - AB[q]["mavyret_q"]                # year to date less the quarter, same release
def implied(q):                                                                # sales implied by Enanta's own reported royalties
    b = sum(R[x] for x in inyear(q)); return 2 * (inv(b + R[q]) - inv(b))
mean = lambda v: sum(v) / len(v)
def forecasts(q):
    f = {}; a = AB[q]; l, y = back(q), back(q, 4); s, b = a["mavyret_q"], before(q)
    f["MAIN"] = contract(s, b)
    def ratio(x): return R[x] / contract(AB[x]["mavyret_q"], before(x)) if x in AB and AB[x]["mavyret_ytd"] is not None else None
    f["S1"] = f["MAIN"] * (ratio(l) or 1)
    rs = [v for v in (ratio(back(q, k)) for k in (1, 2, 3, 4)) if v]; f["S2"] = f["MAIN"] * (mean(rs) if rs else 1)
    vk, vy = a["viekira_q"] or 0, a["viekira_ytd"] or 0; f["S3"] = f["MAIN"] + steps(.375 * vy) - steps(.375 * (vy - vk))
    # A: nothing from AbbVie's sales
    seas = lambda g: mean([g(back(q, 4)) / g(back(q, 5)), g(back(q, 8)) / g(back(q, 9))])
    r = lambda x: R[x]
    f["A1"] = R[l]; f["A2"] = R[y]; f["A3"] = R[y] * R[l] / R[back(q, 5)]; f["A4"] = R[l] * seas(r)
    f["A5"] = (f["A1"] + f["A2"]) / 2; f["A6"] = (f["A1"] + f["A3"]) / 2; f["A7"] = (f["A2"] + f["A3"]) / 2
    f["A8"] = R[y] * sum(R[back(q, k)] for k in (1, 2, 3, 4)) / sum(R[back(q, k)] for k in (5, 6, 7, 8))
    ib = sum(implied(x) for x in inyear(q)); c = lambda v: contract(v, ib)
    il, iy, ig = implied(l), implied(y), implied(y) * implied(l) / implied(back(q, 5))
    f["A9"] = c(il); f["A10"] = c(iy); f["A11"] = c(ig); f["A12"] = c(il * seas(implied)); f["A13"] = c((il + iy) / 2)
    f["A14"] = c((il + ig) / 2); f["A15"] = c((iy + ig) / 2); f["A16"] = c(mean([implied(back(q, k)) for k in (1, 2, 3, 4)]))
    yr = int(q[:4]); g = sorted([o for o in OUT if o["year"] == yr and o["given"] < a["release_date"]], key=lambda o: o["given"]); k = int(q[-1])
    if g:
        Y = g[-1]["musd"]; ly = [implied(f"{yr-1}Q{j}") for j in (1, 2, 3, 4)]
        f["A17"] = c((Y - ib) / (5 - k)); f["A18"] = c(Y * ly[k - 1] / sum(ly)); f["A19"] = c(Y / 4); f["A20"] = c((Y - ib) * ly[k - 1] / sum(ly[k - 1:]))
    else: f["A17"] = f["A18"] = f["A19"] = f["A20"] = f["A9"]
    f["A21"] = c(QOUT[q]) if q in QOUT else f["A17"]                          # amendment 1
    # C: AbbVie's OLDER printed sales, the current release unopened
    sl, sy, s5 = S(l), S(y), S(back(q, 5)); f["C1"] = contract(sl, b); f["C2"] = contract(sy, b) if sy else f["C1"]
    f["C3"] = contract(sy * sl / s5, b) if sy and s5 else f["C1"]; f["C4"] = contract((sl + sy) / 2, b) if sy else f["C1"]
    f["C5"] = contract((sl + sy * sl / s5) / 2, b) if sy and s5 else f["C1"]
    # B: this quarter's sales, with a piece of the contract taken out
    h = [x for x in (back(q, k) for k in (1, 2, 3, 4)) if S(x)]
    f["B1"] = s * sum(R[x] for x in h) / sum(S(x) for x in h); f["B2"] = s * R[l] / sl; f["B3"] = s * R[y] / sy if sy else f["B1"]
    f["B4"] = (f["B2"] + f["B3"]) / 2; f["B5"] = .05 * s; f["B6"] = steps(b + s) - steps(b)
    pr = sum(S(x) for x in (back(q, k) for k in (1, 2, 3)) if S(x)); f["B7"] = contract(s, pr)
    return f
SEEN_YEAR_TOTAL = {"2018Q4", "2019Q1", "2019Q2", "2019Q3"}
if __name__ == "__main__":
    ALL = [q for q in QS if "2018Q3" <= q <= "2026Q3" and q != "2019Q4"]
    miss_in = [q for q in ALL if q not in R or q not in AB or AB[q]["mavyret_ytd"] is None]; print("no inputs, not scored:", miss_in or "none")
    ALL = [q for q in ALL if q not in miss_in]
    lead = {q: (dt.date.fromisoformat(REL[q]) - dt.date.fromisoformat(AB[q]["release_date"])).days for q in ALL}
    print("AbbVie not earlier, not scored:", [q for q in ALL if lead[q] < 1] or "none"); ALL = [q for q in ALL if lead[q] >= 1]
    CNT = [q for q in ALL if not 2020 <= int(q[:4]) <= 2023]; F = {q: forecasts(q) for q in ALL}
    miss = lambda m, hs: 100 * mean([abs(F[h][m] / R[h] - 1) for h in hs]); usd = lambda m, hs: mean([abs(F[h][m] - R[h]) for h in hs])
    win = lambda m, r, hs: sum(abs(F[h][m] - R[h]) < abs(F[h][r] - R[h]) for h in hs)
    names = list(F[ALL[0]]); G = {k: [n for n in names if n[0] == k] for k in "ABCS"}
    best = lambda X, hs: min(X, key=lambda n: miss(n, hs)); hA, hB, hC = (best(G[k], CNT) for k in "ABC")
    print(f"\nquarter  royalty  forecast  miss%   hardest A {hA}  miss%   sales   to date  avg step%  AbbVie      Enanta      lead")
    for q in ALL:
        a = AB[q]; print(f"{q}{' ' if q in CNT else '*'} {R[q]:8.3f} {F[q]['MAIN']:9.3f} {100*(F[q]['MAIN']/R[q]-1):+6.1f} {F[q][hA]:14.3f} {100*(F[q][hA]/R[q]-1):+7.1f} {a['mavyret_q']:7.0f} {a['mavyret_ytd']:8.0f} {200*F[q]['MAIN']/a['mavyret_q']:9.2f}   {a['release_date']}  {REL[q]} {lead[q]:4d}")
    print("* 2020 to 2023, not counted"); L8 = CNT[-8:]
    print(f"\ncounted {len(CNT)}, last 8 {L8[0]} to {L8[-1]}, all {len(ALL)}; lead {min(lead[q] for q in CNT)} to {max(lead[q] for q in CNT)} days, middle {st.median(lead[q] for q in CNT)}")
    print("forecast  miss% counted / last 8 / all    $m counted   main formula wins counted / last 8 / all")
    for n in names:
        w = "" if n == "MAIN" else f"{win('MAIN', n, CNT):3d}/{len(CNT)} {win('MAIN', n, L8)}/{len(L8)} {win('MAIN', n, ALL)}/{len(ALL)}"
        print(f"{n:6s} {miss(n, CNT):8.2f} {miss(n, L8):6.2f} {miss(n, ALL):6.2f} {usd(n, CNT):10.3f}      {w}")
    def grade(m, r, hs, flip=0):
        w, l8 = win(m, r, hs) - flip, win(m, r, hs[-8:]) - flip; mm, mr = miss(m, hs), miss(r, hs)
        g = "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) and l8 >= 5 and mm < mr else "build with caution" if mm <= .9 * mr and w >= .5 * len(hs) else "skip"
        return f"{g} ({w}/{len(hs)}, last 8 {l8}, miss {mm:.2f} against {mr:.2f})"
    print(f"\nGRADE A against {hA}: {grade('MAIN', hA, CNT)}\n  one win flipped: {grade('MAIN', hA, CNT, 1)}")
    AC = best(G["A"] + G["C"], CNT); print(f"stricter, A and C together, against {AC}: {grade('MAIN', AC, CNT)}\n  one win flipped: {grade('MAIN', AC, CNT, 1)}")
    print(f"GRADE B against {hB}: {grade('MAIN', hB, CNT)}\nbest shorter form {hB} against {hA}: {grade(hB, hA, CNT)}")
    for n in G["S"]: print(f"side version {n} against {hA}: {grade(n, hA, CNT)}")
    r5 = [(q, R[q], R[q] / F[q]["MAIN"]) for q in ALL]; print("\nreported / forecast:", ", ".join(f"{q} {x:.3f}" for q, _, x in r5))
    print("\nhardest A by calendar quarter (counted), miss main / A:"); [print("  Q" + k, f"{miss('MAIN', c):.2f} / {miss(hA, c):.2f}, wins {win('MAIN', hA, c)}/{len(c)}") for k in "1234" for c in [[q for q in CNT if q[-1] == k]]]
    print("\nleave one out (hardest of A picked again):")
    for h in CNT:
        c = [x for x in CNT if x != h]; a = best(G["A"], c); print("  without", h, a, grade("MAIN", a, c))
    for t, s in (("whose yearly total was seen", SEEN_YEAR_TOTAL), ("2018Q3 (step table in print only by hearsay)", {"2018Q3"}), ("before 2020", {q for q in CNT if q < "2020"})):
        c = [h for h in CNT if h not in s]; print(f"without quarters {t}: {len(c)} left, wins {win('MAIN', hA, c)}, miss {miss('MAIN', c):.2f} against {miss(hA, c):.2f}")
