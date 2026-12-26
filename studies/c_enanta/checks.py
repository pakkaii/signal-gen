"""Looked at after the first score. Changes no rule and no verdict."""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from score import *
ALL = [q for q in QS if "2018Q3" <= q <= "2026Q3" and q not in ("2019Q4", "2022Q4")]; CNT = [q for q in ALL if not "2020" <= q[:4] <= "2023"]; F = {q: forecasts(q) for q in ALL}; L8 = CNT[-8:]
miss = lambda m, hs: 100 * mean([abs(F[h][m] / R[h] - 1) for h in hs]); win = lambda m, r, hs: sum(abs(F[h][m] - R[h]) < abs(F[h][r] - R[h]) for h in hs)
print("too high in", sum(F[q]["MAIN"] > R[q] for q in CNT), "of", len(CNT), "counted;", sum(F[q]["MAIN"] > R[q] for q in ALL), "of", len(ALL), "all; largest miss", max((round(100*(F[q]["MAIN"]/R[q]-1), 1), q) for q in CNT))
for a in ("S1", "S2"):
    for b in ("B1", "B2", "B3", "B4", "B5", "C5", "A9"): print(a, "against", b, f"{win(a, b, CNT)}/16, last 8 {win(a, b, L8)}, miss {miss(a, CNT):.2f} against {miss(b, CNT):.2f}; last 8 {miss(a, L8):.2f} against {miss(b, L8):.2f}")
print("quarters wholly on the lowest step:", [q for q in CNT if AB[q]["mavyret_ytd"] <= 1000])
print("royalty moved from the quarter before by", [f"{q} {100*(R[q]/R[back(q)]-1):+.0f}%" for q in CNT])
d = lambda m: sum((F[q][m] - R[back(q)]) * (R[q] - R[back(q)]) > 0 for q in CNT); print("right direction against last quarter: MAIN", d("MAIN"), "A9", d("A9"), "of 16")
# next: 2026Q4
ytd = AB["2026Q3"]["mavyret_ytd"]; k = mean([R[q] / contract(AB[q]["mavyret_q"], before(q)) for q in ("2025Q4", "2026Q1", "2026Q2", "2026Q3")]); ib = sum(implied(x) for x in inyear("2026Q4"))
print(f"2026Q4: average ratio {k:.4f}; no-signal A9 {contract(implied('2026Q3'), ib):.2f}; year ago {R['2025Q4']}, year ago x growth {R['2025Q4']*R['2026Q3']/R['2025Q3']:.2f}")
for s in (240, 265, 290, 324): print(f"  if sales are ${s}m: main {contract(s, ytd):.2f}, corrected (S2) {k*contract(s, ytd):.2f}")
