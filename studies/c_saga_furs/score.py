"""Scores the frozen rules once. Inputs: revenue.csv, quarters.csv, sales.csv, shares.csv, data/eurofxref-hist.*"""
import csv, datetime as dt, io, pathlib, sys, zipfile
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
T = {r["half"]: float(r["turnover_meur"]) for r in rd("revenue.csv")}
REL = {r["half"]: r["release_date"] for r in rd("revenue.csv")}
Q = {r["quarter"]: float(r["turnover_meur"]) for r in rd("quarters.csv")}      # 2013Q1 = Nov 2012 to Jan 2013
S = {}
for r in rd("sales.csv"):
    S.setdefault(r["half"], []).append(r)
SH = sorted((r["in_print"], float(r["buyers"]), float(r["producers"])) for r in rd("shares.csv"))
def fx():
    p = next((H / "data").glob("eurofxref-hist.*"))
    t = zipfile.ZipFile(p).read("eurofxref-hist.csv").decode() if p.suffix == ".zip" else p.read_text()
    return {r["Date"]: 1 / float(r["USD"]) for r in csv.DictReader(io.StringIO(t)) if r["USD"] not in ("", "N/A")}
FX = fx()
halves = [f"{y}H{h}" for y in range(2013, 2028) for h in (1, 2)]
prev = lambda h, k=1: halves[halves.index(h) - k] if halves.index(h) >= k else None
def V(h): return sum(float(r["value_meur"]) for r in S[h])
def N(h): return sum(float(r["sold_k"]) for r in S[h])
def O(h): return None if any(r["offered_k"] == "" for r in S[h]) else sum(float(r["offered_k"]) for r in S[h])
def fdate(h): return "2014-03-26" if h == "2014H1" else max(r["closing_notice"] for r in S[h])
def shares(d): return [x for x in SH if x[0] <= d][-1][1:]
def fxgrowth(h):
    y = int(h[:4]); a = dt.date(y - 1, 11, 1) if h[-1] == "1" else dt.date(y, 5, 1); b = dt.date.fromisoformat(fdate(h))
    m = lambda s, e: (lambda v: sum(v) / len(v))([x for d, x in FX.items() if s.isoformat() <= d <= e.isoformat()])
    return m(a, b) / m(a.replace(year=a.year - 1), b.replace(year=b.year - 1))
OUT = {"2020H2": 2019, "2021H2": 2019, "2022H2": 2021, "2023H2": 2022, "2024H2": 2023, "2025H2": 2024}
def forecasts(h):
    y, l = prev(h, 2), prev(h); ya, la = T[y], T[l]; b, p = shares(fdate(h)); r = 1 - b - p
    gv, gn = V(h) / V(y), N(h) / N(y); f = {}
    f["MAIN"] = ya * (b * gv + p * gn + r)
    f["S1"] = ya * (.72 * gv + .18 * gn + .10)
    f["S2"] = la * (b * V(h) / V(l) + p * N(h) / N(l) + r)
    f["A1"] = ya; f["A2"] = la
    ly = prev(h, 3)
    f["A3"] = ya * la / T[ly] if ly in T else ya
    f["A4"] = (ya + la) / 2
    y2 = prev(h, 4); f["A5"] = (ya + T[y2]) / 2 if y2 in T else ya
    yy = int(h[:4]); k, o = ((1, 2) if h[-1] == "1" else (3, 4))
    if f"{yy}Q{k}" in Q and yy in (2014, 2015):
        f["A6"] = Q[f"{yy}Q{k}"] + Q[f"{yy-1}Q{o}"]; f["A7"] = ya * Q[f"{yy}Q{k}"] / Q[f"{yy-1}Q{k}"]
    else: f["A6"] = f["A7"] = ya
    f["A8"] = T[f"{OUT[h]}H1"] + T[f"{OUT[h]}H2"] - T[l] if h in OUT else ya
    f["A9"] = ya * len(S[h]) / len(S[y])
    go = O(h) / O(y) if O(h) and O(y) else None
    f["A10"] = ya * go if go else ya; f["A11"] = ya * ((b + p) * go + r) if go else ya
    d = fxgrowth(h); f["A12"] = ya * d; f["A13"] = ya * (b * d + 1 - b)
    f["B1"] = ya * gv; f["B2"] = ya * gn; f["B3"] = ya * (b * gv + 1 - b); f["B4"] = ya * (p * gn + 1 - p)
    f["B5"] = ya * (b * gv + p * gn) / (b + p); f["B6"] = ya * ((b + p) * gv + r)
    f["B7"] = ya * (gv + 1) / 2; f["B8"] = ya * (gv + gn) / 2; f["B9"] = V(h) * la / V(l)
    return f
if __name__ == "__main__":
    ALL = [h for h in halves if h in T and int(h[:4]) >= 2014 and h in S and prev(h, 2) in S]
    CNT = [h for h in ALL if not 2020 <= int(h[:4]) <= 2023]
    F = {h: forecasts(h) for h in ALL}
    miss = lambda m, hs: 100 * sum(abs(F[h][m] / T[h] - 1) for h in hs) / len(hs)
    eur = lambda m, hs: sum(abs(F[h][m] - T[h]) for h in hs) / len(hs)
    win = lambda m, r, hs: sum(abs(F[h][m] - T[h]) < abs(F[h][r] - T[h]) for h in hs)
    names = list(F[ALL[0]]); A = [n for n in names if n[0] == "A"]; B = [n for n in names if n[0] == "B"]
    print("half     reported  forecast  miss%   year-ago  V/Vya  N/Nya  b    p    forecast date  release     lead")
    for h in ALL:
        y = prev(h, 2); b, p = shares(fdate(h)); lead = (dt.date.fromisoformat(REL[h]) - dt.date.fromisoformat(fdate(h))).days
        print(f"{h}{' ' if h in CNT else '*'} {T[h]:8.1f} {F[h]['MAIN']:9.1f} {100*(F[h]['MAIN']/T[h]-1):+7.1f} {T[y]:9.1f} {V(h)/V(y):7.2f} {N(h)/N(y):6.2f} {b:5.2f}{p:5.2f}  {fdate(h)}  {REL[h]} {lead:5d}")
    print("* ends in 2020 to 2023, not counted\n")
    L8 = CNT[-8:]
    print(f"counted {len(CNT)}, last 8 {L8[0]} to {L8[-1]}, all {len(ALL)}")
    print("forecast  miss% counted / last 8 / all    MEUR counted   main formula wins counted / last 8 / all")
    for n in names:
        w = "" if n == "MAIN" else f"{win('MAIN', n, CNT):3d}/{len(CNT)} {win('MAIN', n, L8)}/8 {win('MAIN', n, ALL)}/{len(ALL)}"
        print(f"{n:6s} {miss(n, CNT):8.1f} {miss(n, L8):6.1f} {miss(n, ALL):6.1f} {eur(n, CNT):10.2f}      {w}")
    def grade(m, r, hs, flip=0):
        w = win(m, r, hs) - flip; l8 = win(m, r, hs[-8:]); mm, mr = miss(m, hs), miss(r, hs)
        g = "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) and l8 - flip >= 5 and mm < mr else "build with caution" if mm <= .9 * mr and w >= .5 * len(hs) else "skip"
        return f"{g} ({w}/{len(hs)}, last 8 {l8 - flip}, miss {mm:.1f} against {mr:.1f})"
    hA, hB = (min(X, key=lambda n: miss(n, CNT)) for X in (A, B))
    print(f"\nGRADE A against {hA}: {grade('MAIN', hA, CNT)}\n  one win flipped: {grade('MAIN', hA, CNT, 1)}")
    print(f"GRADE B against {hB}: {grade('MAIN', hB, CNT)}")
    print(f"best shorter form {hB} against {hA}: {grade(hB, hA, CNT)}")
    print("\nleave one out (grade A, hardest picked again):")
    for h in CNT:
        c = [x for x in CNT if x != h]; a = min(A, key=lambda n: miss(n, c)); print("  without", h, a, grade("MAIN", a, c))
    seen = {"2015H1", "2016H1", "2017H1", "2024H1", "2025H1", "2026H1", "2015H2", "2016H2", "2017H2"}
    part = seen | {"2014H1", "2014H2", "2019H1", "2019H2"}
    for t, s in (("whose own figure the scouts had seen", seen), ("whose own or yearly figure they had seen", part)):
        c = [h for h in CNT if h not in s]
        print(f"without half-years {t}: {len(c)} left, wins {win('MAIN', hA, c)}, miss {miss('MAIN', c):.1f} against {miss(hA, c):.1f}")
