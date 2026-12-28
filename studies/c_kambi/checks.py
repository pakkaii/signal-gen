"""Checks after the first score. Information only: nothing here changes the verdict."""
import collections, datetime as dt
import build_signal as B
import score as Z

M, R, S = Z.read()
T, RV, F = Z.compute(M, R, S)
C = [t for t in T if Z.counted(t)]
riv = {k: {t: RV[t][k] for t in T} for k in RV[T[0]]}
main = {t: F["main"][t][0] for t in T}
h = Z.judge(M, C, main, riv)[0][0]


def line(name, us, Q, r=riv):
    Q = [t for t in Q if t in us and us[t] is not None]
    a, b = Z.judge(M, Q, us, r)
    print(f"{name}: n {len(Q)}, ours {a[1]:.1f}% / {b[1]:.1f}%, hardest {Z.lab(a[0])} {a[2]:.1f}% / {b[2]:.1f}%, won {a[3]} / {b[3]}, last 8 {a[4]} -> {a[5]} / {b[5]}")


def other(name, sig, c="F"):
    s = {Z.idx(k): v for k, v in sig.items()}
    line(name, {t: Z.ours(M, s, t, c)[0] for t in C}, C)


line("main", main, C)
line("without quarters Kambi called unusual, exceptional or record (2017Q1, 2017Q4, 2024Q3, 2026Q2)", main, [t for t in C if Z.name(t) not in ("2017Q1", "2017Q4", "2024Q3", "2026Q2")])
line("without 2017Q1 (told on 5 April)", main, [t for t in C if Z.name(t) != "2017Q1"])
line("without quarters named in the scouts' notes (2017Q4, 2019Q4)", main, [t for t in C if Z.name(t) not in ("2017Q4", "2019Q4")])
line("2017 to 2019", main, [t for t in C if t // 4 < 2020])
line("2024 on", main, [t for t in C if t // 4 > 2023])
line("all scored, with 2020 to 2023", main, T)
v = collections.Counter(Z.judge(M, [t for t in C if t != x], main, riv)[0][5] for x in C)
print("each quarter left out once:", dict(v))
for lg in B.LG:
    other("without league " + lg, B.build(leagues=[x for x in B.LG if x != lg]))
for K in (10, 30, 40):
    other(f"K = {K}", B.build(K=K))
for H in (45, 85):
    other(f"home bonus {H}", B.build(HOME=H))
for cut in (1, 3, 5, 10):
    recs = []
    for lg in B.LG:
        recs += [r for r in B.rate(B.load(lg), lg=lg) if (Z.qend(r[0].year * 4 + (r[0].month - 1) // 3) - r[0]).days >= cut]
    other(f"last {cut} days of each quarter left out", B.quarters(recs))
M2 = dict(M)
M2.update({Z.idx("2016Q1"): 6.9, Z.idx("2016Q2"): 6.6, Z.idx("2016Q4"): 6.7})
print("2016 on the new definition (6.9, 6.6, 6.7 as printed later; third quarter unchanged):")
rv2 = {t: Z.rivals(M2, R, t) for t in T}
line("  main", {t: Z.ours(M2, S, t)[0] for t in T}, C, {k: {t: rv2[t][k] for t in T} for k in riv})
# how strong is the link at all?
for ti, G in (("2015 to 2019", [t for t in S if 2015 <= t // 4 < 2020]), ("2020 to 2023", [t for t in S if 2020 <= t // 4 < 2024]), ("2024 on", [t for t in S if t // 4 > 2023]), ("all", list(S))):
    for c in ("F", "V1", "V2", "V3", "B4", "B5"):
        xy = []
        for t in G:
            b = Z.before(S, t, c)
            p = [M.get(t - j) for j in range(1, 5)]
            if t in M and b is not None and S[t][c] is not None and None not in p:
                xy.append((S[t][c] - b, M[t] - Z.avg(p)))
        mx, my = Z.avg([x for x, _ in xy]), Z.avg([y for _, y in xy])
        sxy = sum((x - mx) * (y - my) for x, y in xy)
        sxx, syy = sum((x - mx) ** 2 for x, _ in xy), sum((y - my) ** 2 for _, y in xy)
        print(f"link {ti}, {c}: n {len(xy)}, correlation {sxy / (sxx * syy) ** .5:+.2f}, slope {sxy / sxx:+.2f}, usual size of the surprise change {(sxx / len(xy)) ** .5:.1f} points")
right = [(main[t] - RV[t]["a4"]) * (M[t] - RV[t]["a4"]) > 0 for t in C]
print("right side of the four-quarter average:", sum(right), "of", len(C))
print("bias of the main formula (forecast less printed), share of margin:", round(100 * Z.avg([(main[t] - M[t]) / M[t] for t in C]), 1), "%")
