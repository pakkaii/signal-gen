"""Scores the frozen rules once. Inputs: output.csv, plans.csv, plants.csv (from the notices), data/sun.csv (weather office)."""
import csv, datetime as dt, pathlib, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
add = lambda m, k: (lambda n: f"{n // 12}-{n % 12 + 1:02d}")(int(m[:4]) * 12 + int(m[5:]) - 1 + k)
fy = lambda m: int(m[:4]) + (int(m[5:]) >= 7)
mean = lambda v: sum(v) / len(v)
WEAR = 0.995
FIRST, SCORE_FROM = "2017-07", "2018-07"                    # 15 plants from July 2017
STATION = {"桐生奥沢": 47624, "元紋別": 47435, "室蘭八丁平": 47423, "遠軽清川": 47435, "伊予中山町出渕": 47887, "中標津緑ヶ丘": 47420,
           "安平遠浅": 47424, "豊頃": 47417, "名護二見": 47940, "遠軽東町": 47435, "高松国分寺町新居": 47891, "都城安久町": 47829,
           "豊川御津町佐脇浜": 47653, "山口秋穂西": 47784, "山口佐山": 47784}
MW = {"桐生奥沢": 1.33, "元紋別": 1.40, "室蘭八丁平": 1.24, "遠軽清川": 1.12, "伊予中山町出渕": 1.23, "中標津緑ヶ丘": 1.93, "安平遠浅": 1.16,
      "豊頃": 1.02, "名護二見": 8.44, "遠軽東町": 1.24, "高松国分寺町新居": 2.43, "都城安久町": 1.44, "豊川御津町佐脇浜": 1.80, "山口秋穂西": 1.24, "山口佐山": 2.35}
BREAK = {47784: "2012-10"}                                  # the office's own red line: only months after it make the normal
O, DATE, SIZE = ({r["month"]: f(r[c]) for r in rd("output.csv")} for c, f in (("output_kwh", float), ("notice_date", str), ("mw", float)))
PLAN = {r["month"]: float(r["plan_kwh"]) for r in rd("plans.csv")}      # as first printed for that fund year
PRINT = {r["month"]: r["in_print"] for r in rd("plans.csv")}
SHARE = {}
for r in rd("plants.csv"): SHARE.setdefault(r["month"], {})[r["plant"]] = float(r["plan_kwh"])
SUN = {(int(r["station"]), r["month"]): float(r["hours"]) for r in rd("data/sun.csv") if "]" not in r["mark"]}

def ratio(st, m):
    n = [SUN[st, x] for x in (add(m, -12 * i) for i in range(1, 11)) if (st, x) in SUN and x > BREAK.get(st, "0")]
    assert len(n) >= 3
    return SUN[st, m] / mean(n)
def S(m, how="mw"):
    if how == "nago": return ratio(47940, m)
    w = MW if how == "mw" else {p: 1 for p in MW} if how == "equal" else SHARE[add(m, -12)] if how == "share" and add(m, -12) in SHARE else SHARE[m]
    return sum(w[p] * ratio(STATION[p], m) for p in MW) / sum(w[p] for p in MW)
def sf(how, _c={}):
    def g(m):
        if (how, m) not in _c: _c[how, m] = S(m, how)
        return _c[how, m]
    return g
def total(f): return sum(PLAN[m] for m in PLAN if fy(m) == f)
def carried(m):                                             # last fund year's plan for the month, moved by the last yearly step of the old plan
    if fy(m) >= 2027: return PLAN[add(m, -12)] * total(2026) / total(2025)
    return PLAN[add(m, -12)] * (total(fy(m) - 1) / total(fy(m) - 2) if fy(m) >= 2020 else WEAR)
def day(m): return add(m, 1) + "-01"                        # forecast date
def basis(m): return PLAN[m] if fy(m) <= 2026 and PRINT[m] < day(m) else carried(m)
def series(m): return PLAN[m] if fy(m) <= 2026 else carried(m)          # plan series behind past ratios
R = lambda m: O[m] / series(m)
def slope(m, s):                                            # how strongly output follows sunshine, from months before m only
    h = [x for x in O if FIRST <= x < m]
    b, a = np.polyfit([s(x) - 1 for x in h], [R(x) for x in h], 1)
    return min(1.0, max(0.0, b / a))
L6 = lambda m, n: [add(m, -i) for i in range(1, n + 1)]
def forecasts(m):
    assert DATE[add(m, -1)] < day(m)
    L = lambda n: [x for x in (add(m, -i) for i in range(1, n + 1)) if x >= FIRST]
    same = lambda n: [x for x in (add(m, -12 * i) for i in range(1, n + 1)) if x in O]
    full = lambda x: O[x] * SIZE["2018-06"] / SIZE[x]        # 13-plant months before July 2017 scaled up by panel size
    ya, P, f = add(m, -12), basis(m), {}
    def model(how, k=None, lvl=True, clear=True):
        s = sf(how); kk = slope(m, s) if k is None else k; g = lambda x: 1 + kk * (s(x) - 1)
        lev = mean([R(x) / (g(x) if clear else 1) for x in L(12)]) if lvl else 1
        return P * lev * g(m), kk, g
    f["MAIN"], k, g = model("mw")
    f["S1"] = model("share")[0]
    f["S2"] = mean([full(x) / (g(x) if x >= FIRST else 1) for x in same(3)]) * g(m)
    r12 = mean([R(x) for x in L(12)])
    f["A1"] = PLAN[m] if PRINT[m] < day(m) else carried(m)
    f["A2"] = P * r12
    f["A3"] = O[ya]
    for n, a in ((2, "A4"), (3, "A5"), (5, "A6")): f[a] = mean([full(x) for x in same(n)])
    sr = lambda n: mean([R(x) for x in same(n) if x >= FIRST])
    f["A7"], f["A8"] = P * sr(2), P * sr(3)
    f["A9"], f["A10"], f["A11"] = (f["A2"] + f["A3"]) / 2, (f["A2"] + f["A4"]) / 2, (f["A2"] + f["A5"]) / 2
    f["A12"] = mean([full(x) * WEAR ** i for i, x in enumerate(same(3), 1)]); f["A13"] = O[ya] * WEAR
    b4 = [add(m, -i) for i in range(13, 25)]
    f["A14"] = O[ya] * (sum(O[x] for x in L(12)) / sum(full(x) for x in b4) if all(x in O for x in b4) else 1)
    f["A15"] = f["A5"] * r12 / mean([R(x) for x in L(36)])
    f["A16"] = O[ya] * O[add(m, -1)] / full(add(m, -13))
    f["A17"], f["A18"], f["A19"], f["A20"] = P * R(add(m, -1)), P * mean([R(x) for x in L(3)]), P * mean([R(x) for x in L(24)]), P * mean([R(x) for x in L(36)])
    f["A21"] = (f["A2"] + f["A8"]) / 2
    if fy(m) >= 2027 and PRINT[m] < day(m): f["A22"] = PLAN[m] * mean([O[x] / PLAN[x] for x in L(12) if fy(x) == fy(m)] or [1])
    else: f["A22"] = f["A2"]
    f["A23"] = f["A2"] * (29 / 28 if m[5:] == "02" and int(m[:4]) % 4 == 0 else 1)
    f["A24"], f["A25"] = (f["A19"] + f["A5"]) / 2, (f["A1"] + f["A2"]) / 2
    f["A26"], f["A27"], f["A28"] = mean([full(x) for x in same(4)]), mean([full(x) for x in same(6)]), mean([full(x) for x in same(20)])
    usual = lambda c: mean([full(x) for x in O if x < m and x[5:] == c[5:]])       # average of that calendar month over all earlier years
    for n, a in ((3, "A29"), (4, "A30"), (6, "A31")): f[a] = usual(m) * sum(full(x) for x in L6(m, n)) / sum(usual(x) for x in L6(m, n))
    for a, b in (("A32", "A3"), ("A33", "A4"), ("A34", "A5"), ("A35", "A26"), ("A36", "A28"), ("A37", "A29"), ("A38", "A31")): f[a] = (f["A1"] + f[b]) / 2
    f["A39"], f["A40"] = P * mean([R(x) for x in L(4)]), P * mean([R(x) for x in L(6)])
    for n, a in ((3, "A41"), (4, "A42"), (6, "A43")): f[a] = mean([O[x] for x in L6(m, n)])
    f["B1"] = model("mw", lvl=False)[0]
    f["B2"] = model("mw", k=1)[0]
    f["B3"] = model("mw", clear=False)[0]
    f["B4"] = model("nago")[0]
    f["B5"] = model("equal")[0]
    f["B6"] = O[ya] / g(ya) * g(m)
    f["B7"] = f["A5"] * g(m)
    f["B8"] = O[ya] * (1 + k * (sf("mw")(m) / sf("mw")(ya) - 1))
    return f, k
if __name__ == "__main__":
    ALL = [m for m in sorted(O) if m >= SCORE_FROM and (dt.date.fromisoformat(DATE[m]) - dt.date.fromisoformat(day(m))).days >= 2]
    CNT = [m for m in ALL if not "2020" <= m[:4] <= "2023"]
    FK = {m: forecasts(m) for m in ALL}; F = {m: v[0] for m, v in FK.items()}
    miss = lambda n, hs: 100 * mean([abs(F[m][n] / O[m] - 1) for m in hs])
    win = lambda a, b, hs: sum(abs(F[m][a] - O[m]) < abs(F[m][b] - O[m]) for m in hs)
    names = list(F[ALL[0]]); A = [n for n in names if n[0] == "A"]; B = [n for n in names if n[0] == "B"]; L8 = CNT[-8:]
    hA, hB = (min(X, key=lambda n: miss(n, CNT)) for X in (A, B))
    print(f"month     output MWh  forecast  miss%  {hA} miss%  sunshine  strength  forecast date  notice      lead")
    for m in ALL:
        print(f"{m}{' ' if m in CNT else '*'} {O[m]/1000:10.1f} {F[m]['MAIN']/1000:9.1f} {100*(F[m]['MAIN']/O[m]-1):+6.1f} {100*(F[m][hA]/O[m]-1):+9.1f} {sf('mw')(m):9.2f} {FK[m][1]:9.2f}  {day(m)}     {DATE[m]} {(dt.date.fromisoformat(DATE[m])-dt.date.fromisoformat(day(m))).days:4d}")
    print("* in 2020 to 2023, not counted\n")
    print(f"counted {len(CNT)}, last 8 {L8[0]} to {L8[-1]}, all {len(ALL)}\nforecast  miss% counted / last 8 / all    main formula wins counted / last 8 / all")
    for n in names:
        print(f"{n:6s} {miss(n, CNT):8.2f} {miss(n, L8):6.2f} {miss(n, ALL):6.2f}      " + ("" if n == "MAIN" else f"{win('MAIN', n, CNT):3d}/{len(CNT)} {win('MAIN', n, L8)}/8 {win('MAIN', n, ALL)}/{len(ALL)}"))
    def grade(a, b, hs, flip=0):
        w, l8, x, y = win(a, b, hs) - flip, win(a, b, hs[-8:]) - flip, miss(a, hs), miss(b, hs)
        g = "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) and l8 >= 5 and x < y else "build with caution" if x <= .9 * y and w >= .5 * len(hs) else "skip"
        return f"{g} ({w}/{len(hs)}, last 8 {l8}, miss {x:.2f} against {y:.2f})"
    print(f"\nGRADE A against {hA}: {grade('MAIN', hA, CNT)}\n  one win flipped: {grade('MAIN', hA, CNT, 1)}")
    print(f"GRADE B against {hB}: {grade('MAIN', hB, CNT)}\nbest shorter form {hB} against {hA}: {grade(hB, hA, CNT)}")
    for v in ("S1", "S2"): print(f"side version {v} against {hA}: {grade(v, hA, CNT)}")
    out = {}
    for d in CNT:
        c = [x for x in CNT if x != d]; a = min(A, key=lambda n: miss(n, c)); out.setdefault((a, grade("MAIN", a, c).split(" (")[0]), []).append(d)
    print("leave one month out (hardest picked again):", {k: len(v) if len(v) > 5 else v for k, v in out.items()})
    for t, c in (("July 2018, whose direction the tester had seen", [m for m in CNT if m != "2018-07"]), ("2018 and 2019 only", [m for m in CNT if m < "2020"]), ("2024 on", [m for m in CNT if m > "2024"]),
                 ("months under the new plan left out", [m for m in CNT if m < "2026-07"]), ("without months in cable_theft list", [m for m in CNT if m not in ("2024-02", "2024-03", "2024-04", "2024-05", "2024-06")])):
        print(f"{t}: {len(c)} months, against {hA}: {win('MAIN', hA, c)} won, miss {miss('MAIN', c):.2f} against {miss(hA, c):.2f}")
