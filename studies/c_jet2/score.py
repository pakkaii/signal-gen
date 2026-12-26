"""Scores the frozen rules once. Inputs: company.csv, outlook.csv, signal.csv. y = the half October (y-1) to March y."""
import csv, datetime as dt, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
C = {int(r["year_to_march"]): r for r in rd("company.csv")}
FY = {y: float(r["full_year_m"]) for y, r in C.items() if r["full_year_m"]}
H1 = {y: float(r["first_half_m"]) for y, r in C.items() if r["first_half_m"]}
LF = {y: float(r["first_half_load_factor"]) for y, r in C.items() if r["first_half_load_factor"]}
REL = {y: dt.date.fromisoformat(r["results_date"]) for y, r in C.items() if r["results_date"]}
O = {int(r["year_to_march"]): r for r in rd("outlook.csv")}
S = {}
for r in rd("signal.csv"): S.setdefault(int(r["half_ending_march"]), {})[r["window"]] = (float(r["passengers"]), dt.date.fromisoformat(r["latest_run_date"]))
T = {y: FY[y] - H1[y] for y in FY if y in H1}
ALLOW = dt.timedelta(days=5)
def easter(y):
    a, b, c = y % 19, y // 100, y % 100; d, e = divmod(b, 4); f = (b + 8) // 25; g = (b - f + 1) // 3; h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4); l = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451; n, p = divmod(h + l - 7 * m + 114, 31)
    return dt.date(y, n, p + 1)
def days(y): return (dt.date(y, 3, 31) - dt.date(y - 1, 9, 30)).days
def eff(y):
    s = easter(y); return days(y) + sum((s + dt.timedelta(days=k)) <= dt.date(y, 3, 31) for k in range(-9, 8))
def late(y): return S[y]["oct_mar"][1] + ALLOW >= REL[y]      # March file not safely in print
def fdate(y): return S[y]["oct_feb" if late(y) else "oct_mar"][1] + ALLOW
def num(y, k):
    v = O.get(y, {}).get(k, ""); return float(v) if v else None
def forecasts(y):
    ya, F = T[y - 1], {}; g = lambda w: S[y][w][0] / S[y - 1][w][0]
    F["MAIN"] = ya * g("oct_feb" if late(y) else "oct_mar")
    thin = (REL[y] - S[y]["oct_mar"][1]).days < 14
    F["S1"] = ya * g("oct_feb" if thin else "oct_mar")
    h = H1[y] / H1[y - 1]; w = ya / T[y - 2] if y - 2 in T else None; y2 = T.get(y - 2)
    n = num(y, "winter_seats_nov"); n = 1 + n / 100 if n is not None else 1
    f = num(y, "winter_seats_latest"); f = 1 + f / 100 if f is not None else n
    b = LF[y - 1] if y - 1 in LF else None; l = LF[y] / b if y in LF and b else 1
    p = num(y, "winter_load_change_pts"); lw = 1 + p / b if p is not None and b else l
    q = num(y, "company_number_m"); d = days(y) / days(y - 1); e = eff(y) / eff(y - 1)
    w1 = w if w else 1
    F["A1"] = ya; F["A2"] = ya * h; F["A3"] = ya * n; F["A4"] = ya * f; F["A5"] = ya * n * l; F["A6"] = ya * f * lw
    F["A7"] = ya * w1; F["A8"] = (ya + y2) / 2 if y2 else ya; F["A9"] = ya * (1 + h) / 2; F["A10"] = ya * (h + w1) / 2
    F["A11"] = ya * (h + f) / 2; F["A12"] = ya * (w1 + f) / 2; F["A13"] = ya * (h + w1 + f) / 3; F["A14"] = ya * (1 + f) / 2
    F["A15"] = ya * (1 + w1) / 2; F["A16"] = ya * (h + f * lw) / 2; F["A17"] = F["A8"] * h; F["A18"] = 2 * ya - y2 if y2 else ya
    F["A19"] = q if q is not None else F["A2"]; F["A20"] = q if q is not None else F["A4"]
    F["A21"] = ya * d; F["A22"] = F["A2"] * d; F["A23"] = F["A4"] * d
    F["A24"] = ya * e; F["A25"] = F["A2"] * e; F["A26"] = F["A4"] * e; F["A27"] = F["A11"] * e; F["A28"] = F["A16"] * e
    F["A29"] = F["A6"] * e; F["A30"] = F["A13"] * e
    has = num(y, "winter_seats_nov") is not None or num(y, "winter_seats_latest") is not None
    F["A31"] = F["A4"] if has else F["A2"]; F["A32"] = F["A6"] if has else F["A2"]
    F["B1"] = ya * g("oct_feb"); F["B2"] = ya * g("jan_mar"); F["B3"] = ya * g("mar"); F["B4"] = S[y]["oct_mar"][0] / 1e6
    F["B5"] = H1[y] * S[y]["oct_mar"][0] / S[y]["apr_sep"][0]
    fy = lambda k: S[k]["oct_mar"][0] + S[k]["apr_sep"][0]
    F["B6"] = FY[y - 1] * fy(y) / fy(y - 1) - H1[y]; F["B7"] = ya * (1 + g("oct_mar")) / 2
    return F
if __name__ == "__main__":
    ALL = [y for y in range(2010, 2027) if y in T and y - 1 in T and y in S and y - 1 in S and REL[y] > S[y]["oct_feb"][1] + ALLOW]
    CNT = [y for y in ALL if not 2020 <= y <= 2023]
    X = {y: forecasts(y) for y in ALL}
    miss = lambda m, ys: 100 * sum(abs(X[y][m] / T[y] - 1) for y in ys) / len(ys)
    win = lambda m, r, ys: sum(abs(X[y][m] - T[y]) < abs(X[y][r] - T[y]) for y in ys)
    names = list(X[ALL[0]]); A = [n for n in names if n[0] == "A"]; B = [n for n in names if n[0] == "B"]
    print("half to March  reported m  forecast m  miss%  year-ago m  CAA growth  1st-half growth  March file run  forecast date  results     run-to-results days")
    for y in ALL:
        s = S[y]["oct_mar"]
        print(f"{y}{' ' if y in CNT else '*'} {T[y]:12.3f} {X[y]['MAIN']:10.3f} {100*(X[y]['MAIN']/T[y]-1):+8.2f} {T[y-1]:9.3f} {s[0]/S[y-1]['oct_mar'][0]:10.4f} {H1[y]/H1[y-1]:12.4f}         {s[1]}      {fdate(y)}     {REL[y]} {(REL[y]-s[1]).days:5d}{'  Oct-Feb used' if late(y) else ''}")
    print("* ends in 2020 to 2023, not counted\n")
    L8 = CNT[-8:]; NP = [y for y in ALL if y not in (2021, 2022)]
    print(f"counted {len(CNT)}, last 8 {L8[0]} to {L8[-1]}, all {len(ALL)}, all without 2021 and 2022 {len(NP)}")
    print("forecast  miss% counted / last 8 / all / all without 2021 and 2022    main formula wins counted / last 8 / all")
    for n in names:
        w = "" if n == "MAIN" else f"{win('MAIN', n, CNT):3d}/{len(CNT)} {win('MAIN', n, L8)}/{len(L8)} {win('MAIN', n, ALL)}/{len(ALL)}"
        print(f"{n:6s} {miss(n, CNT):8.2f} {miss(n, L8):7.2f} {miss(n, ALL):8.1f} {miss(n, NP):8.2f}      {w}")
    def grade(m, r, ys, flip=0):
        w = win(m, r, ys) - flip; l8 = win(m, r, ys[-8:]) - flip; mm, mr = miss(m, ys), miss(r, ys)
        g = "too few" if len(ys) < 12 else "worth building" if w >= .7 * len(ys) and l8 >= 5 and mm < mr else "build with caution" if mm <= .9 * mr and w >= .5 * len(ys) else "skip"
        return f"{g} ({w}/{len(ys)}, last 8 {l8}, miss {mm:.2f} against {mr:.2f})"
    hA, hB = (min(Z, key=lambda n: miss(n, CNT)) for Z in (A, B))
    print(f"\nGRADE A against {hA}: {grade('MAIN', hA, CNT)}\n  one win flipped: {grade('MAIN', hA, CNT, 1)}\n  S1 against {hA}: {grade('S1', hA, CNT)}")
    print(f"GRADE B against {hB}: {grade('MAIN', hB, CNT)}\nbest shorter form {hB} against {hA}: {grade(hB, hA, CNT)}")
    print("rival with the most wins against us:", min((win('MAIN', n, CNT), n) for n in A))
    print("\nleave one out (grade A, hardest picked again):")
    for y in CNT:
        c = [x for x in CNT if x != y]; a = min(A, key=lambda n: miss(n, c)); print("  without", y, a, grade("MAIN", a, c))
    for t, s in (("partly seen before (2016-2018, 2025, 2026)", {2016, 2017, 2018, 2025, 2026}), ("partly seen, with 2015", {2015, 2016, 2017, 2018, 2025, 2026}),
                 ("with fewer than 14 days from run to results", {y for y in CNT if (REL[y] - S[y]["oct_mar"][1]).days < 14}),
                 ("with a break in the company's definition", {y for y in CNT if C[y]["definition_break"] or C[y - 1]["definition_break"]})):
        c = [y for y in CNT if y not in s]
        if c: a = min(A, key=lambda n: miss(n, c)); print(f"without halves {t}: {len(c)} left, against {hA} {win('MAIN', hA, c)} wins, miss {miss('MAIN', c):.2f} against {miss(hA, c):.2f}; hardest there {a}: {win('MAIN', a, c)} wins, {miss(a, c):.2f}")
