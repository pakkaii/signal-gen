"""checks.py: how fragile the first score is. Nothing here changes the verdict's formula."""
import random, statistics as st
import score as S
from score import F, C, REV, REL, NOTICE, RIV, miss, avg, wins, run, back, vol
L8 = C[-8:]; M = [p for p in C if p > "2023"]; E = [p for p in C if p < "2020"]
print("LEAD, days from notice to revenue:", {p: (REL[p] - NOTICE[p]).days for p in C}, "\n middle", st.median((REL[p] - NOTICE[p]).days for p in C))
print("\nHARDEST RIVAL PICKED AFRESH ON EACH SET")
for n, ps in [("counted", C), ("2016 to 2019", E), ("2024 on", M), ("last 8", L8)]:
    h = min(RIV, key=lambda r: avg(ps, r)); print(f"  {n:13s} {h:18s} {avg(ps, h):.2f}%  MAIN {avg(ps, 'MAIN'):.2f}%  won {wins(ps, 'MAIN', h)} of {len(ps)}")
print("  MAIN against each rival on 2024 on:", {r: f"{wins(M, 'MAIN', r)} of {len(M)}, {avg(M, r):.2f}%" for r in RIV})
print("\nWIN MARGINS against all_vehicles (points; plus = we were closer):", {p: round(miss(p, "all_vehicles") - miss(p, "MAIN"), 1) for p in C})
print("\nTHE CLOSER OF THE TWO HARDEST each quarter (nobody could know which):", sum(miss(p, "MAIN") < min(miss(p, "all_vehicles"), miss(p, "year_ago_x_growth")) for p in C), "of", len(C))
G = run(1.0); print("\nNO SPLIT BUT WITH THE YIELD STEP (truck weight 1): miss", round(avg(C, "MAIN", G), 2), " MAIN closer in", sum(miss(p, "MAIN") < miss(p, "MAIN", G) for p in C), "of", len(C), "; last 8", round(avg(L8, "MAIN", G), 2), sum(miss(p, "MAIN") < miss(p, "MAIN", G) for p in L8))
# rival: steady price rise. 3% a year put on the counts, as the company's own slides show about 3 to 4% for 2016 to 2019
for r in (.02, .03, .04):
    k = [abs(F[p]["all_vehicles"] * (1 + r) / REV[p] - 1) * 100 for p in C]
    print(f"HINDSIGHT RIVAL all vehicles x {1 + r}: {sum(k) / len(k):.2f}%, last 8 {sum(k[-8:]) / 8:.2f}%, MAIN closer in {sum(miss(p, 'MAIN') < x for p, x in zip(C, k))} of {len(C)}, last 8 {sum(miss(p, 'MAIN') < x for p, x in list(zip(C, k))[-8:])}")
print("\nEASTER: yield growth used and found"); 
def yg(x): t, c, a, b = vol(x); return REV[x] / REV[back(x, 4)] / (.5 + .5 * S.FX[x] / S.FX[back(x, 4)]) / ((2 * t + c) / (2 * a + b))
print({p: round((yg(p) - 1) * 100, 1) for p in sorted(REV) if p >= "2015Q1" and vol(p) and back(p, 4) in REV})
# rounding: figures since late 2022 (and Q4 2016, Q4 2017) are only known to the nearest million
random.seed(2); keep = dict(REV); R = []
rounded = [p for p in REV if p in ("2016Q4", "2017Q4") or p >= "2022Q4" and p not in ("2023Q1", "2023Q2", "2023Q3")]
for _ in range(1000):
    for p in rounded: REV[p] = keep[p] + random.uniform(-.5, .5)
    f = run(); R.append((sum(miss(p, "MAIN", f) < miss(p, "all_vehicles", f) for p in C), sum(miss(p, "MAIN", f) < miss(p, "all_vehicles", f) for p in L8)))
REV.update(keep)
print("\nROUNDING of whole-million figures drawn 1,000 times: wins", {k: sum(r[0] == k for r in R) for k in range(13, 22)}, "; 70% kept in", sum(r[0] >= 16.1 for r in R) / 1000, "; at least 5 of last 8 in", sum(r[1] >= 5 for r in R) / 1000)
# the two quarters whose notice is not in the store: forecast as if it had come on the 11th
import datetime as dt
for p, d in (("2018Q2", dt.date(2018, 7, 11)), ("2018Q3", dt.date(2018, 10, 11))): NOTICE[p] = d
f = run(); print("\nIF THE TWO MISSING 2018 NOTICES WERE COUNTED:", {p: {n: round((f[p][n] / REV[p] - 1) * 100, 2) for n in ("MAIN", "all_vehicles", "year_ago_x_growth")} for p in ("2018Q2", "2018Q3")})
