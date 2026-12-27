"""Looked at after the first score; changes nothing in the verdict.  python -X utf8 later_checks.py > out_later.txt"""
import re, statistics as st, openpyxl
import score as s
R, C, M = s.R, s.C, s.M
ok = s.ok; S = lambda q: s.table[q][0]
print("Signed miss of the main formula (+ = forecast too high):", " ".join(f"{s.qs(q)} {S(q)['main']/R[q]-1:+.0%}" for q in ok))
for t, ks in (("2015-2019", [q for q in ok if q // 4 < 2020]), ("2024-2026", [q for q in ok if q // 4 > 2023])):
    e = [S(q)["main"] / R[q] - 1 for q in ks]; k = [R[q] / C[q] for q in ks]
    print(f"{t}: average signed miss {st.mean(e):+.1%}; too high in {sum(x > 0 for x in e)} of {len(e)}; revenue / customs: middle {st.median(k):.2f}, spread (standard deviation / mean) {st.stdev(k)/st.mean(k):.0%}")
yr = {y: round(sum(R[y*4+i] for i in range(4)) / sum(C[y*4+i] for i in range(4)), 2) for y in list(range(2014, 2026)) if all(y*4+i in R for i in range(4))}; print(f"Yearly revenue / customs: {min(yr.values())} to {max(yr.values())} over {len(yr)} years")
def corr(a, b): return st.correlation(a, b)
ks = [q for q in ok if q - 1 in R and q - 1 in C]
import math
print("Correlation of quarter-on-quarter change, revenue with customs:", round(corr([math.log(R[q]/R[q-1]) for q in ks], [math.log(C[q]/C[q-1]) for q in ks]), 2))
# customs month shifted: would the figure fit better if booked a month earlier or later?
mk = sorted(M)
for sh in (-1, 0, 1):
    v = {}
    for q in R:
        m = [mk.index(x) + sh for x in s.months(q) if x in M]
        if len(m) == 3 and 0 <= min(m) and max(m) < len(mk): v[q] = sum(M[mk[i]] for i in m)
    k2 = [q for q in ok if q in v and q - 1 in v]
    print(f"  customs months shifted by {sh:+d}: correlation {corr([math.log(R[q]/R[q-1]) for q in k2], [math.log(v[q]/v[q-1]) for q in k2]):.2f} on {len(k2)}")
# how much customs values change after the first yearly file
f = lambda y: list(openpyxl.load_workbook(s.H / f"customs/{y}.xlsx", read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True))
mg = f("merged_2022_2025"); h = next(r for r in mg if any("Código Arancelario" in str(c) for c in r)); k = next(j for j, c in enumerate(h) if "Código Arancelario" in str(c))
for y in (2022, 2023, 2024, 2025):
    j = next(i for i, c in enumerate(h) if str(c).strip() in (str(y), f"{y}.0")); t = sum(float(r[j] or 0) for r in mg if re.fullmatch(r"2601\d{4}", str(r[k]).strip()))
    a = sum(M[f"{y}-{m:02d}"] for m in range(1, 13)) * 1e6
    print(f"  {y}: merged file of 31 March 2026 against the yearly file used: {t/a-1:+.2%}")
# side score: 'Ventas productos mineros' of the spreadsheet (may be restated)
L = [[c for c in r if c is not None] for r in openpyxl.load_workbook(s.H / "raw/plan_2026Q3.xlsx", data_only=True).active.iter_rows(values_only=True)]
hd = next(r for r in L if r and r[0] == "CMP"); sp = next(r for r in L if r and r[0] == "Ventas productos mineros")
V = {s.qi(f"20{a[2:4]}Q{a[0]}"): b / 1000 for a, b in zip([x for x in hd[1:] if re.fullmatch(r"\dQ\d\d", str(x))], sp[2:])}
sg = {s.qs(q): round(R[q] / V[q], 2) for q in V if q in R and q >= 2024 * 4}; print(f"Segment revenue / mining product sales, 2024 on: {min(sg.values())} to {max(sg.values())}, above 1.02 in {[k for k, v in sg.items() if v > 1.02]}")
keep = dict(R); R.update(V)
r2 = [q for q in ok if q // 4 > 2023]
n = {q: (s.ours(q), s.rivals(q)) for q in r2}
nm = [x for x in n[r2[0]][1] if all(n[q][1].get(x) for q in r2)]
mi = lambda q, x: abs(x / V[q] - 1)
hh = min(nm, key=lambda x: st.mean(mi(q, n[q][1][x]) for q in r2)); a = [mi(q, n[q][0]["main"]) for q in r2]; b = [mi(q, n[q][1][hh]) for q in r2]
print(f"Product sales 2024-2026, not counted: won {sum(x < y for x, y in zip(a, b))} of {len(r2)}, miss {st.mean(a):.1%} against {st.mean(b):.1%} [{hh}]")
R.clear(); R.update(keep)
print("Without the ship loader quarters 2018Q4-2019Q4:"); s.show("  main", [q for q in ok if not 2018*4+3 <= q <= 2019*4+3])
