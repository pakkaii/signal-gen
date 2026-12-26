"""Scores the frozen rules once. Inputs: revenue.csv (quarter, value, release_date, print first/later, source),
data/month.csv and data/days.csv from make_signal.py."""
import csv, datetime as dt, pathlib, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
RR = {r["quarter"]: r for r in rd("revenue.csv")}; R = {q: float(r["value"]) for q, r in RR.items()}
QS = [f"{y}Q{k}" for y in range(2014, 2028) for k in (1, 2, 3, 4)]
back = lambda q, k=1: QS[QS.index(q) - k]
def qm(q): y, k = int(q[:4]), int(q[-1]); return [f"{y}-{m:02d}" for m in range(3 * k - 2, 3 * k + 1)]
W = {r["month"]: (float(r["won"]), float(r["tickets"])) for r in rd("data/month.csv")}
DAY = {}
for r in rd("data/days.csv"): DAY.setdefault(r["day"][:7], []).append((float(r["cgv_own"]), float(r["cgv_all"]), float(r["all"])))
won = lambda q: sum(W[m][0] for m in qm(q)); tix = lambda q: sum(W[m][1] for m in qm(q))
def share(ms, j): d = [x for m in ms for x in DAY.get(m, [])]; return sum(x[j] for x in d) / sum(x[2] for x in d)
def S(q, j=0, w=0): return sum(W[m][w] * (share([m], j) if len(DAY.get(m, [])) >= 4 else share(qm(q), j)) for m in qm(q))
def own(q): d = [x for m in qm(q) for x in DAY.get(m, [])]; return sum(x[0] for x in d) / len(d)
FB = {}
def forecasts(q):
    l, y, y1, y2 = back(q), back(q, 4), back(q, 5), back(q, 8); f = {}; ya = R[y]; G = S(q) / S(y); N = won(q) / won(y); has = lambda *a: all(x in R for x in a)
    def fb(name, ok, val, alt): f[name] = val() if ok else alt; (None if ok else FB.setdefault(q, []).append(name))
    f["MAIN"] = ya * G
    okS = has(l, y1) and all(DAY.get(m) for a in (l, y1) for m in qm(a))
    fb("S1", okS, lambda: f["MAIN"] * R[l] / (R[y1] * S(l) / S(y1)), f["MAIN"])
    f["S2"] = ya * (1 / 3 + 2 / 3 * G); f["S3"] = ya * S(q, 1) / S(y, 1)
    f["A2"] = ya; fb("A1", has(l), lambda: R[l], ya); fb("A3", has(l, y1), lambda: ya * R[l] / R[y1], ya)
    fb("A4", has(l, y1, y2, back(q, 9)), lambda: R[l] * (R[y] / R[y1] + R[y2] / R[back(q, 9)]) / 2, f["A3"])
    f["A5"] = (f["A1"] + ya) / 2; f["A6"] = (f["A1"] + f["A3"]) / 2; f["A7"] = (ya + f["A3"]) / 2
    p, o = [back(q, k) for k in (1, 2, 3, 4)], [back(q, k) for k in (5, 6, 7, 8)]
    fb("A8", has(*p, *o), lambda: ya * sum(R[x] for x in p) / sum(R[x] for x in o), f["A3"]); fb("A9", has(y2), lambda: (ya + R[y2]) / 2, ya); f["A10"] = (ya + f["A8"]) / 2
    f["N1"] = ya * N; NL = won(l) / won(y1); d = lambda g: 1 / 3 + 2 / 3 * g
    fb("N2", has(l, y1), lambda: f["N1"] * R[l] / (R[y1] * NL), f["N1"]); f["N3"] = (f["N1"] + f["N2"]) / 2
    fb("N4", has(l), lambda: R[l] * won(q) / won(l), f["N1"]); f["N5"] = ya * d(N); f["N6"] = ya * tix(q) / tix(y)
    f["N7"] = f["N6"] * (won(l) / tix(l)) / (won(y1) / tix(y1)); f["N8"] = (f["N1"] + f["N4"]) / 2; f["N9"] = (f["N1"] + ya) / 2; f["N10"] = (f["N1"] + f["A3"]) / 2
    fb("N11", has(l, y1), lambda: f["N5"] * R[l] / (R[y1] * d(NL)), f["N5"])
    f["C1"] = ya * G / N; f["C2"] = ya * own(q) / own(y); f["C3"] = ya * S(q, 0, 1) / S(y, 0, 1)
    return f
SEEN = {"2024Q1", "2026Q3", "2019Q1", "2019Q2", "2019Q3", "2019Q4", "2017Q3"}
if __name__ == "__main__":
    CNT = [q for q in QS if q in R and back(q, 4) in R and not 2020 <= int(q[:4]) <= 2023 and RR[q]["target"] == "yes"]
    F = {q: forecasts(q) for q in CNT}; mean = lambda v: sum(v) / len(v)
    qe = lambda q: (dt.date(int(q[:4]) + (q[-1] == "4"), int(q[-1]) * 3 % 12 + 1, 1) + dt.timedelta(1))
    lead = {q: (dt.date.fromisoformat(RR[q]["release_date"]) - qe(q)).days for q in CNT}
    miss = lambda m, hs: 100 * mean([abs(F[h][m] / R[h] - 1) for h in hs]); win = lambda m, r, hs: sum(abs(F[h][m] - R[h]) < abs(F[h][r] - R[h]) for h in hs)
    names = list(F[CNT[0]]); G = {k: [n for n in names if n[0] == k] for k in "ANCS"}; best = lambda X, hs: min(X, key=lambda n: miss(n, hs))
    hA, hN = best(G["A"], CNT), best(G["N"], CNT)
    print(f"quarter reported  growth% | main  miss% | {hA} miss% | {hN} miss% | N1 miss% | takings growth%, share growth%, own share% | lead, print")
    for q in CNT:
        e = lambda m: 100 * (F[q][m] / R[q] - 1); y = back(q, 4)
        print(f"{q} {R[q]:8.0f} {100*(R[q]/R[y]-1):+7.1f} | {F[q]['MAIN']:6.0f} {e('MAIN'):+6.1f} | {e(hA):+6.1f} | {e(hN):+6.1f} | {e('N1'):+6.1f} | {100*(won(q)/won(y)-1):+6.1f} {100*(S(q)/S(y)/(won(q)/won(y))-1):+5.1f} {100*share(qm(q),0):5.1f} | {lead[q]} {RR[q]['print']}")
    L8 = CNT[-8:]; print(f"\ncounted {len(CNT)}; last 8 {L8[0]} to {L8[-1]}; lead {min(lead.values())} to {max(lead.values())}, middle {st.median(lead.values())}")
    print("fall-backs:", {k: v for k, v in FB.items()} or "none")
    def table(hs, title):
        print(f"\n{title}: {len(hs)} quarters\nforecast miss% all / last 8   main's wins all / last 8")
        for n in names: print(f"{n:5s} {miss(n, hs):7.2f} {miss(n, hs[-8:]):7.2f}      " + ("" if n == "MAIN" else f"{win('MAIN', n, hs)}/{len(hs)} {win('MAIN', n, hs[-8:])}/{len(hs[-8:])}"))
    table(CNT, "Counted")
    def grade(m, r, hs, flip=0):
        w, l8 = win(m, r, hs) - flip, win(m, r, hs[-8:]) - flip; a, b = miss(m, hs), miss(r, hs)
        g = "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) and l8 >= 5 and a < b else "build with caution" if a <= .9 * b and w >= .5 * len(hs) else "skip"
        return f"{g} ({w}/{len(hs)}, last 8 {l8}, miss {a:.2f} against {b:.2f})"
    print(f"\nSTEP A (the verdict) against {hA}: {grade('MAIN', hA, CNT)}\n  one win flipped: {grade('MAIN', hA, CNT, 1)}")
    print(f"STEP B against {hN}: {grade('MAIN', hN, CNT)}\ndoes the share add anything, against N1: {grade('MAIN', 'N1', CNT)}\nnational takings alone, N1 against {hA}: {grade('N1', hA, CNT)}\nbest with takings {hN} against {hA}: {grade(hN, hA, CNT)}")
    for n in G["S"] + G["C"]: print(f"{n} against {hA}: {grade(n, hA, CNT)}")
    def sub(t, hs):
        if hs: a, b = best(G["A"], hs), best(G["N"], hs); print(f"{t}: A {a} {grade('MAIN', a, hs)} | B {b} {grade('MAIN', b, hs)}")
    print(); sub("2024 on", [q for q in CNT if q >= "2024"]); sub("without partly seen", [q for q in CNT if q not in SEEN]); sub("first prints only", [q for q in CNT if RR[q]["print"] == "first"]); sub("no fall-backs", [q for q in CNT if q not in FB])
    big = sorted(CNT, key=lambda q: -abs(R[q] / R[back(q, 4)] - 1))[:max(1, len(CNT) // 3)]; sub("big moves " + " ".join(sorted(big)), sorted(big))
    print("\nleave one out:"); [sub("  without " + h, [q for q in CNT if q != h]) for h in CNT]
