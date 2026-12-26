"""score.py [folder]: scores the frozen rules once. Inputs (from this folder, or a test folder):
data/revenue.csv (month, value_myen, notice_date), data/cinemas.csv (the same),
data/weeks.csv (page, posted, week_end, rank, title, dist, we, tot), data/titles.csv (title, toho 1/0).
Misses month by month go to data/by_month.txt only (kept local), never to the screen."""
import csv, datetime as dt, math, pathlib, statistics as st, sys
import numpy as np
from scipy.optimize import nnls
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent)
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
D = dt.date.fromisoformat; DAY = dt.timedelta(1)
R = {r["month"]: float(r["value_myen"]) for r in rd("data/revenue.csv")}
NOT = {r["month"]: D(r["notice_date"]) for r in rd("data/revenue.csv")}
CIN = {r["month"]: (float(r["value_myen"]), D(r["notice_date"])) for r in rd("data/cinemas.csv")}
TOHO = {r["title"]: r["toho"] == "1" for r in rd("data/titles.csv")}
def mm(m, k):                                   # month k months later
    y, a = divmod(int(m[:4]) * 12 + int(m[5:]) - 1 + k, 12); return f"{y}-{a + 1:02d}"
def days(m):
    a = D(m + "-01"); b = D(mm(m, 1) + "-01"); return [a + DAY * i for i in range((b - a).days)]
P = {}                                          # Sunday -> page
for r in rd("data/weeks.csv"):
    p = D(r["posted"]); sun = D(r["week_end"])
    q = P.setdefault(sun, {"posted": p, "page": r["page"], "f": {}})
    if q["page"] == r["page"]: q["f"][int(r["rank"])] = (r["title"], float(r["we"]) / 1e6 if r["we"] else None)
SUN = sorted(P)
def drop(c):                                    # usual fall per rank, in logs, from pages in print by c
    a, b = [], []
    for s in SUN:
        if P[s]["posted"] > c: continue
        y = [(k, v[1]) for k, v in sorted(P[s]["f"].items()) if v[1]]
        for (i, u), (j, v) in zip(y, y[1:]): (a if i >= 2 else b).append(math.log(u / v) / (j - i))
    return st.median(a if len(a) >= 10 else a + b)
def fill(s, d):                                 # rank -> yen (million), gaps filled
    f = P[s]["f"]; y = {k: v[1] for k, v in f.items() if v[1]}
    if not y: return None
    o = {}
    for k in range(1, 11):
        lo = [i for i in y if i <= k]; hi = [i for i in y if i >= k]
        if k in y: o[k] = y[k]
        elif lo and hi:
            i, j = max(lo), min(hi); o[k] = math.exp(math.log(y[i]) + (math.log(y[j]) - math.log(y[i])) * (k - i) / (j - i))
        elif lo: o[k] = y[max(lo)] * math.exp(-d * (k - max(lo)))
        else: o[k] = y[min(hi)] * math.exp(d * (min(hi) - k))
    return o
def weekly(c, how):                             # Sunday -> this week's amount for Toho's films, pages in print by c
    d = drop(c); out = {}; last = None
    for s in SUN:
        if P[s]["posted"] > c: break
        f = P[s]["f"]; T = [k for k, v in f.items() if TOHO.get(v[0])]
        if how == "count": out[s] = float(len(T)); continue
        if how == "ranks": out[s] = sum(math.exp(-d * (k - 1)) for k in T); continue
        if how == "printed": out[s] = sum(f[k][1] or 0 for k in T); continue
        o = fill(s, d) or last
        if o: out[s] = sum(o[k] for k in T); last = o
    return out
def S(m, c, W, how="mon"):                      # month's sum of weekly amounts, shared out by days
    if how == "sunday": return sum(v for s, v in W.items() if s.isoformat()[:7] == m)
    shift = 4 if how == "fri" else 0; ks = sorted(W); tot = 0.0
    for x in days(m):
        s = x + DAY * ((7 - x.isoweekday()) % 7)                     # Sunday of the Monday-to-Sunday week
        if shift: s = x - DAY * ((x.isoweekday() - 5) % 7) + DAY * 2   # Friday-to-Thursday week
        if s in W: v = W[s]
        else:
            b = [k for k in ks if k < s]; a = [k for k in ks if s < k < s + DAY * 60]
            if not a and how == "covered": continue
            v = (W[b[-1]] + W[a[0]]) / 2 if a and b else W[b[-1]] if b else W[a[0]]
        tot += v / 7
    return tot
def ok(y): return not 2020 <= y <= 2022
def same(m, n, skip=False):                     # the n latest earlier figures for the same calendar month
    o = []
    k = 1
    while len(o) < n and mm(m, -12 * k) in R:
        if not skip or ok(int(m[:4]) - k): o.append(R[mm(m, -12 * k)])
        k += 1
    return o
mean = lambda v: sum(v) / len(v)
def openings(m, c):                             # share of the month left when each new Toho title first shows in the top ten
    o = 0
    for t, s in FIRST.items():
        fri = s - DAY * 2
        if fri.isoformat()[:7] == m and P[s]["posted"] <= c: L = days(m); o += (L[-1] - fri).days / len(L) + 1 / len(L)
    return o
FIRST = {}
for s in SUN:
    for t, _ in P[s]["f"].values():
        if TOHO.get(t) and t not in FIRST: FIRST[t] = s
def forecasts(m, lead=5, end=False):
    c = NOT[m] - DAY * lead if not end else days(m)[-1]
    f = {}; W = weekly(c, "main"); back = [mm(m, -k) for k in range(1, 13)]
    k12 = lambda w, how="mon": sum(R[b] for b in back) / sum(S(b, c, w, how) for b in back)
    s = S(m, c, W); f["MAIN"] = s * k12(W)
    if end: return f
    f["S1"] = S(m, c, W, "fri") * k12(W, "fri")
    ya = mm(m, -12); f["S2"] = s * R[ya] / S(ya, c, W)
    f["S3"] = s * mean([R[b] / S(b, c, W) for b in back])
    # grade A: nothing from the rankings (A18, A19 use only which titles opened)
    a2, a3, x2, x3 = mean(same(m, 2)), mean(same(m, 3)), mean(same(m, 2, 1)), mean(same(m, 3, 1))
    l = mm(m, -1); L3 = [mm(m, -k) for k in (1, 2, 3)]; g3 = sum(R[b] for b in L3)
    f["A1"] = R[ya]; f["A2"] = a2; f["A3"] = a3; f["A2x"] = x2; f["A3x"] = x3; f["A4"] = R[l]
    f["A5"] = R[l] * sum(same(m, 5, 1)) / sum(same(l, 5, 1)); f["A5b"] = R[l] * sum(same(m, 3)) / sum(same(l, 3))
    f["A6"] = R[ya] * g3 / sum(R[mm(b, -12)] for b in L3); f["A6l"] = R[ya] * R[l] / R[mm(l, -12)]
    f["A6y"] = R[ya] * sum(R[b] for b in back) / sum(R[mm(b, -12)] for b in back)
    f["A7"] = a2 * g3 / sum(mean(same(b, 2)) for b in L3); f["A8"] = a3 * g3 / sum(mean(same(b, 3)) for b in L3)
    f["A8x"] = x3 * g3 / sum(mean(same(b, 3, 1)) for b in L3)
    f["A9"] = (R[ya] + R[l]) / 2; f["A10"] = (a3 + R[l]) / 2; f["A10x"] = (x3 + R[l]) / 2
    f["A11"] = (a3 + f["A5"]) / 2; f["A12"] = (f["A6"] + f["A5"]) / 2; f["A12b"] = (f["A6"] + a3) / 2
    y12 = sum(R[b] for b in back); f["A13"] = y12 / 12
    sh = [R[mm(m, -12 * k)] / sum(R[mm(m, -12 * k + j)] for j in range(-11, 1)) for k in (1, 2, 3) if mm(m, -12 * k - 11) in R]
    f["A14"] = y12 * mean(sh); f["A15"] = math.exp(mean([math.log(v) for v in same(m, 3)])); f["A15x"] = math.exp(mean([math.log(v) for v in same(m, 3, 1)]))
    f["A20"] = math.sqrt(f["A15"] * R[l]); f["A21"] = math.sqrt(f["A15"] * f["A5"])
    if m in CIN and CIN[m][1] <= c and all(b in CIN for b in back):
        f["A16"] = R[ya] * CIN[m][0] / CIN[ya][0]; f["A17"] = CIN[m][0] * y12 / sum(CIN[b][0] for b in back)
        f["A17b"] = CIN[m][0] * R[ya] / CIN[ya][0] / 2 + f["A17"] / 2; f["A17c"] = f["A17"]; f["A17d"] = f["A17"]
    else: f["A16"], f["A17"], f["A17b"], f["A17c"], f["A17d"] = R[ya], a3, a3, x3, f["A15x"]
    tr = [b for b in sorted(R) if "2015-04" <= b < m and ok(int(b[:4])) and b[:4] != "2023" or "2023-02" <= b < m]
    X = np.array([[R[mm(b, -1)], openings(b, c)] for b in tr]); Y = np.array([R[b] for b in tr])
    w = 1 / Y; co, _ = nnls(X * w[:, None], Y * w); f["A18"] = max(co @ [R[l], openings(m, c)], .1 * a3); f["A19"] = (f["A18"] + a3) / 2
    # grade B: shorter forms that use the rankings
    w = weekly(c, "printed"); f["B1"] = S(m, c, w) * k12(w)
    w = weekly(c, "count"); f["B2"] = S(m, c, w) * k12(w)
    w = weekly(c, "ranks"); f["B3"] = S(m, c, w) * k12(w)
    f["B4"] = s; b0 = [mm("2015-03", k) for k in range(12)]
    f["B4b"] = s * sum(R[b] for b in b0) / sum(S(b, c, W) for b in b0)
    f["B5"] = R[ya] * s / S(ya, c, W); f["B6"] = R[l] * s / S(l, c, W)
    f["B7"] = S(m, c, W, "sunday") * k12(W, "sunday"); f["B8"] = S(m, c, W, "covered") * k12(W)
    return f
SEEN = {"2016-09", "2016-11", "2019-06", "2024-05", "2024-06", "2024-07", "2024-09", "2025-02", "2025-07", "2025-08"}
if __name__ == "__main__":
    CNT = [mm("2016-03", k) for k in range(46)] + [mm("2024-01", k) for k in range(35)]
    F = {m: forecasts(m) for m in CNT}
    miss = lambda n, ms: 100 * mean([abs(F[m][n] / R[m] - 1) for m in ms])
    yen = lambda n, ms: mean([abs(F[m][n] - R[m]) for m in ms])
    win = lambda n, r, ms: sum(abs(F[m][n] - R[m]) < abs(F[m][r] - R[m]) for m in ms)
    names = list(F[CNT[0]]); A = [n for n in names if n[0] == "A"]; B = [n for n in names if n[0] == "B"]
    bm = open(H / "data" / "by_month.txt", "w", encoding="utf-8")
    print("month    forecast date   used to   notice     lead   miss% (signed)   hardest rival's miss%", file=bm)
    hA, hB = (min(X, key=lambda n: miss(n, CNT)) for X in (A, B))
    for m in CNT:
        c = NOT[m] - DAY * 5; u = max(P[s]["posted"] for s in SUN if P[s]["posted"] <= c)
        print(f"{m}  {c}  {u}  {NOT[m]}  {(NOT[m]-u).days:3d}  {100*(F[m]['MAIN']/R[m]-1):+7.1f}  {100*(F[m][hA]/R[m]-1):+7.1f}", file=bm)
    bm.close(); E1, E2, L8 = [m for m in CNT if m < "2020"], [m for m in CNT if m > "2020"], CNT[-8:]
    print(f"\ncounted {len(CNT)}; 2016-19 {len(E1)}; 2024-26 {len(E2)}; last 8 {L8[0]} to {L8[-1]}")
    print("forecast  miss% counted / 2016-19 / 2024-26 / last 8   million yen   main formula's wins, same order")
    for n in names:
        w = "" if n == "MAIN" else " ".join(f"{win('MAIN', n, x):3d}/{len(x)}" for x in (CNT, E1, E2, L8))
        print(f"{n:5s} " + " ".join(f"{miss(n, x):7.1f}" for x in (CNT, E1, E2, L8)) + f" {yen(n, CNT):9.0f}    {w}")
    def grade(m, r, hs, flip=0):
        w = win(m, r, hs) - flip; l8 = win(m, r, hs[-8:]) - flip; a, b = miss(m, hs), miss(r, hs)
        g = "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) and l8 >= 5 and a < b else "build with caution" if a <= .9 * b and w >= .5 * len(hs) else "skip"
        return f"{g} ({w}/{len(hs)}, last 8 {l8}, miss {a:.1f} against {b:.1f})"
    pick = lambda X, hs: min(X, key=lambda n: miss(n, hs))
    print(f"\nGRADE A against {hA}: {grade('MAIN', hA, CNT)}\n  one win flipped: {grade('MAIN', hA, CNT, 1)}")
    print(f"GRADE B against {hB}: {grade('MAIN', hB, CNT)}")
    print(f"best shorter form {hB} against {hA}: {grade(hB, hA, CNT)}")
    for t, hs in (("2016-19 only", E1), ("2024-26 only", E2), ("without months partly seen before", [m for m in CNT if m not in SEEN])):
        a = pick(A, hs); print(f"{t}: against {a} (hardest there): {grade('MAIN', a, hs)}; against {hA}: {grade('MAIN', hA, hs)}")
    lo = {m: grade("MAIN", pick(A, [x for x in CNT if x != m]), [x for x in CNT if x != m]) for m in CNT}
    print("leave one out, verdicts:", {g: sum(v.startswith(g) for v in lo.values()) for g in ("worth building", "build with caution", "skip")})
    print("each month's own hardest rival (chosen with hindsight, for information): main closer than all rivals in", sum(all(abs(F[m]['MAIN'] - R[m]) < abs(F[m][a] - R[m]) for a in A) for m in CNT))
    ew = {m: forecasts(m, end=True)["MAIN"] for m in CNT}
    print(f"forecast made on the last day of the month: miss {100*mean([abs(ew[m]/R[m]-1) for m in CNT]):.1f}, wins against {hA} {sum(abs(ew[m]-R[m]) < abs(F[m][hA]-R[m]) for m in CNT)}/{len(CNT)}")
    big = sorted(CNT, key=lambda m: -abs(math.log(R[m] / R[mm(m, -12)])))[:27]
    print(f"27 biggest moves on the year: {grade('MAIN', hA, big)}")
