"""Looked at after the first score. Changes no rule and no verdict."""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from score import *
ODD = ("2019Q4", "2022Q2", "2022Q3"); ALL = [q for q in QS if "2018Q3" <= q <= "2026Q3" and q not in ODD]; CNT = [q for q in ALL if not "2020" <= q[:4] <= "2023" and q != "2019Q1"]; F = {q: forecasts(q) for q in ALL}; L8 = CNT[-8:]
miss = lambda m, hs: 100 * mean([abs(F[h][m] / R[h] - 1) for h in hs]); win = lambda m, r, hs: sum(abs(F[h][m] - R[h]) < abs(F[h][r] - R[h]) for h in hs)
A = [n for n in F[ALL[0]] if n[0] == "A"]; b = min(A, key=lambda n: miss(n, ALL))
print(f"all {len(ALL)} quarters without the three milestone quarters: MAIN {miss('MAIN', ALL):.2f}; A1e {miss('A1e', ALL):.2f}, wins {win('MAIN', 'A1e', ALL)}; hardest there {b} {miss(b, ALL):.2f}, wins {win('MAIN', b, ALL)}")
M = [q for q in ALL if q not in ("2023Q3", "2023Q4")]; print(f"also without 2023Q3 and 2023Q4: {len(M)}, MAIN {miss('MAIN', M):.2f}, A1e {miss('A1e', M):.2f}, wins {win('MAIN', 'A1e', M)}")
l = min(A, key=lambda n: miss(n, L8)); print(f"hardest of A on the last 8 alone: {l} {miss(l, L8):.2f} against {miss('MAIN', L8):.2f}, wins {win('MAIN', l, L8)}")
for m in ("S1", "S2", "S3", "B2", "B3"): print(m, f"counted {miss(m, CNT):.2f}, last 8 {miss(m, L8):.2f}, since 2024Q2 {miss(m, CNT[5:]):.2f}; MAIN since 2024Q2 {miss('MAIN', CNT[5:]):.2f}")
C = lambda q: .02 * SA[q] * FX[q]
print("second half of 2023 together: royalty", round(R["2023Q3"] + R["2023Q4"], 2), "2 percent of sales", round(C("2023Q3") + C("2023Q4"), 2), "| 2023Q3 against Shingrix alone", round(R["2023Q3"] / (.02 * SH["2023Q3"] * FX["2023Q3"]), 3), "| Arexvy 2023Q3 at 2 percent", round(.02 * AR["2023Q3"] * FX["2023Q3"], 2), "| excess in 2023Q4", round(R["2023Q4"] - C("2023Q4"), 2))
for t, h in (("2018Q2 to 2019Q3", [q for q in R if "2018Q2" <= q <= "2019Q3"]), ("2020Q1 to 2022Q1", [q for q in R if "2020Q1" <= q <= "2022Q1"]), ("2022Q2 and Q3 with milestone", ["2022Q2", "2022Q3"]), ("2022Q4 to 2023Q4", [q for q in R if "2022Q4" <= q <= "2023Q4"]), ("2024Q1 to 2026Q3", [q for q in R if q >= "2024Q1"])):
    print("reported over 2 percent of sales,", t, round(sum(R[q] + MS[q] for q in h) / sum(C(q) for q in h), 3))
print("too high in", sum(F[q]["MAIN"] > R[q] for q in CNT), "of", len(CNT))
q = "2026Q4"; fx = FX[q]; r = [R[x] / C(x) for x in ("2025Q4", "2026Q1", "2026Q2", "2026Q3")]
print(f"next, 2026Q4: rate so far {fx:.4f}; formula {.02*fx:.5f} x sales; last four ratios {[round(x,3) for x in r]} mean {mean(r):.3f}; last quarter {R['2026Q3']}, in pounds {R['2026Q3']/FX['2026Q3']*fx:.2f}, year ago {R['2025Q4']}, year ago x growth {R['2025Q4']*R['2026Q3']/R['2025Q3']:.2f}")
print("Shingrix share of the two together, last four quarters:", round(sum(SH[x] for x in ("2025Q4","2026Q1","2026Q2","2026Q3")) / sum(SA[x] for x in ("2025Q4","2026Q1","2026Q2","2026Q3")), 3), "| royalty at 2 percent on Arexvy alone, those four quarters", round(sum(.02*AR[x]*FX[x] for x in ("2025Q4","2026Q1","2026Q2","2026Q3")), 1))
for s in (1000, 1100, 1200): print("  if sales are", s, "->", round(.02 * s * fx, 2))
