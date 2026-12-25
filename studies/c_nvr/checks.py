"""Looks taken AFTER the first score. Nothing here changes the verdict. Run: python -X utf8 checks.py (needs data/)."""
from score import *
M1, M2, A, H = "1 backlog only", "2 MAIN backlog + outside", "A share trend carried on", "year ago x latest growth"
cnt = [i for i in F if out20(i) and M2 in F[i] and rev.get(i)]; wide = [i for i in F if out20(i) and rev.get(i)]
def cmp(t, qs, a, b, X=None):
    m = lambda i, k: abs((X[k][i] if X and k in X else F[i][k]) / rev[i] - 1) * 100
    print(f"  {t:44s} {a[:28]:28s} {avg([m(i, a) for i in qs]):5.2f}%  vs {b[:26]:26s} {avg([m(i, b) for i in qs]):5.2f}%  won {sum(m(i, a) < m(i, b) for i in qs)} of {len(qs)}")
print("1. Main against the hardest simple forecast")
cmp("counted", cnt, M2, H); cmp("last 8", cnt[-8:], M2, H); cmp("counted, 2015Q1 out (weight was a set 0.5)", cnt[1:], M2, H)
print("   leave one out: main - hardest, range", *(f"{f([avg([miss(i, M2) - miss(i, H) for i in cnt if i != d]) for d in cnt]):+.2f}" for f in (min, max)))
print("2. Outside signals against backlog only"); cmp("counted", cnt, M2, M1); cmp("counted, 2015Q1 out", cnt[1:], M2, M1); cmp("last 8", cnt[-8:], M2, M1); cmp("2020 to 2023", [i for i in F if not out20(i)], M2, M1)
print("3. How well the outside readings follow NVR's own share delivered (year on year, ln)")
def corr(xy):
    n = len(xy); mx, my = avg([x for x, _ in xy]), avg([y for _, y in xy])
    return sum((x - mx) * (y - my) for x, y in xy) / math.sqrt(sum((x - mx) ** 2 for x, _ in xy) * sum((y - my) ** 2 for _, y in xy)), sum(x * y for x, y in xy) / sum(x * x for x, _ in xy)
for t, qs in (("2014Q1 on, all", range(ix("2014Q1"), ix("2026Q3") + 1)), ("outside 2020 to 2023", [i for i in range(ix("2014Q1"), ix("2026Q3") + 1) if out20(i)]), ("2024 on", range(ix("2024Q1"), ix("2026Q3") + 1))):
    for nme, k in (("both", 0), ("Census", 2), ("KB Home", 3)):
        xy = [(zval(i)[k], math.log(share(i) / share(i - 4))) for i in qs if zval(i)[k] is not None and share(i) and share(i - 4)]
        print(f"  {t:24s} {nme:8s} n={len(xy)} correlation {corr(xy)[0]:+.2f} slope through zero {corr(xy)[1]:+.2f}")
print("4. Where the miss of forecast 1 comes from (counted): homes against price")
hm = [abs(F[i]["_"]["homes"] / settled[i] - 1) * 100 for i in cnt]; pm = [abs(F[i]["_"]["price"] / perhome(i) - 1) * 100 for i in cnt]
print(f"  homes {avg(hm):.2f}%  price {avg(pm):.2f}%")
print("5. Side version A (own trend carried on) against the hardest simple forecast")
cmp("counted", cnt, A, H); cmp("last 8", cnt[-8:], A, H); cmp("2015 to 2019", [i for i in cnt if i // 4 < 2020], A, H); cmp("2024 on", [i for i in cnt if i // 4 > 2023], A, H); cmp("2020 to 2023", [i for i in F if not out20(i)], A, H)
d = {q: avg([miss(i, H) - miss(i, A) for i in cnt if i != q]) for q in cnt}; q = min(d, key=d.get); print(f"  without its most helpful quarter {nm(q)}: gain falls from {avg([miss(i, H) - miss(i, A) for i in cnt]):.2f} to {d[q]:.2f} points")
X = {"A2 trend, last price": {i: bu[i - 1] * share(i - 4) * share(i - 1) / share(i - 5) * perhome(i - 1) for i in F if bu.get(i - 1)}}; A2 = "A2 trend, last price"
print("   A2 = the same with last quarter's price, a new version made after the score, for the quarters without a backlog price")
cmp("31 quarters", wide, A2, H, X); cmp("the 12 not in the main count", [i for i in wide if i not in cnt], A2, H, X); cmp("counted", cnt, A2, H, X)
for i in cnt: print("  ", nm(i), *(f"{k[:2]} {(F[i][k] / rev[i] - 1) * 100:+.1f}" for k in (M2, M1, A, H)))
print("6. Next quarter, 2026Q4")
i = ix("2026Q4"); homes = bu[i - 1] * share(i - 4); pr = bp[i - 1] * ratio(i - 1); c, cd, n = census(i)
print(f"  share a year ago {share(i-4):.4f}, homes {homes:.0f}, price {pr:.1f}, backlog only ${homes*pr/1e3:.0f}m; A ${homes*pr*share(i-1)/share(i-5)/1e3:.0f}m; year ago x growth ${F[i][H]/1e3:.0f}m")
print(f"  Census change {c:+.3f} ({n} month, released {cd}); KB Home {kb(i)}; main has no forecast until KB Home's quarter is in the SEC file; shares last quarter {share(i-1):.4f}, a year before {share(i-5):.4f}")
xy = [(zval(j)[0], math.log(share(j) / share(j - 4))) for j in range(ix("2014Q1"), i) if zval(j)[0] is not None and share(j) and share(j - 4)]; w = corr(xy)[1]
print(f"  weight now {w:.2f}; Census alone would put it at ${homes*pr*math.exp(w*c)/1e3:.0f}m")
L = [(results[j] - max(zval(j)[1], results[j - 1])).days for j in cnt]; print("7. Lead days", min(L), sorted(L)[len(L) // 2], max(L), f"average {avg(L):.0f}")
print("8. Second figure: price per home settled (revenue / homes), counted quarters")
P = {"main price": lambda i: F[i]["_"]["price"], "last quarter": lambda i: perhome(i - 1), "year ago": lambda i: perhome(i - 4), "year ago x latest growth": lambda i: perhome(i - 4) * perhome(i - 1) / perhome(i - 5), "last plus last change": lambda i: 2 * perhome(i - 1) - perhome(i - 2), "average of last four": lambda i: avg([perhome(i - k) for k in (1, 2, 3, 4)]), "average same quarter, two years": lambda i: (perhome(i - 4) + perhome(i - 8)) / 2}
pmiss = lambda i, k: abs(P[k](i) / perhome(i) - 1) * 100
for k in P:
    q8 = [i for i in cnt if perhome(i - 8)] if "two years" in k else cnt
    print(f"  {k:32s} {avg([pmiss(i, k) for i in q8]):.2f}%  last 8 {avg([pmiss(i, k) for i in cnt[-8:]]):.2f}%  main closer in {sum(pmiss(i, 'main price') < pmiss(i, k) for i in q8)} of {len(q8)}, last 8: {sum(pmiss(i, 'main price') < pmiss(i, k) for i in cnt[-8:])}")
print("9. Share of the opening backlog settled in the quarter")
for y in range(2014, 2027): print("  ", y, *(f"{share(y*4+k)*100:.0f}%" if share(y * 4 + k) else "-" for k in range(4)))
print("10. Without one unusual quarter"); [cmp("without " + nm(q), [i for i in cnt if i != q], M2, H) for q in (ix("2026Q1"), ix("2024Q1"), ix("2019Q1"))]
print("    best and worst single quarter to drop, main - hardest:", *(nm(f(cnt, key=lambda d: avg([miss(i, M2) - miss(i, H) for i in cnt if i != d]))) for f in (min, max)))
cov = [i for i in F if not out20(i)]
print("11. Price per home, 2020 to 2023:", *(f"{k} {avg([pmiss(i, k) for i in cov]):.2f}% (main closer {sum(pmiss(i, 'main price') < pmiss(i, k) for i in cov)})" for k in ("main price", "last quarter", "average of last four", "year ago x latest growth")), sep="\n   ")
print("    counted, leaning:", f"{avg([(P['main price'](i) / perhome(i) - 1) * 100 for i in cnt]):+.2f}%", "| next quarter:", f"{bp[ix('2026Q3')] * ratio(ix('2026Q3')):.1f}")
print("12. Remaining wins for the table"); cmp("B1, 31 quarters", wide, "B1 backlog, last price", H); cmp("C, counted", cnt, "C fixed weight 0.5", H); cmp("without 2026Q3", [i for i in cnt if nm(i) != "2026Q3"], M2, H); cmp("B1, the 12 not in the main count", [i for i in wide if i not in cnt], "B1 backlog, last price", H); cmp("B2, the same 12", [i for i in wide if i not in cnt], "B2 backlog + outside, last price", H)
