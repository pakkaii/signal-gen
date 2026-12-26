"""Checks made AFTER the first score; none can change the verdict."""
import math, statistics as st
import score as s
A0 = s.build(12); C = [r for r in A0 if r["lead"] >= 5 and not 2020 <= int(r["q"][:4]) <= 2023]
A = [k for k in C[0]["f"] if k[0] == "A"]; h = "A_half_last_yearago|open_either"
def show(t, R):
    hh = min(A, key=lambda k: s.avg(R, k)); print(f"{t:58} {s.wins(R,'MAIN',hh)}/{len(R)}  {s.avg(R,'MAIN'):.1f} v {s.avg(R,hh):.1f}  median {st.median(s.miss(r,'MAIN') for r in R):.1f} v {st.median(s.miss(r,hh) for r in R):.1f}  {s.grade(R,'MAIN',hh)}  [{hh}]")
show("counted", C)
big = sorted(C, key=lambda r: -s.miss(r, h))
for n in (1, 2, 3, 4, 5): show(f"without the rival's {n} worst: {','.join(r['q'] for r in big[:n])}"[:58], [r for r in C if r not in big[:n]])
mine = sorted(C, key=lambda r: -s.miss(r, "MAIN")); show("without our two worst: " + ",".join(r["q"] for r in mine[:2]), [r for r in C if r not in mine[:2]])
m = sum(r["act"] for r in C) / len(C); err = lambda k: sum(abs(r["f"][k] - r["act"]) for r in C) / len(C) / m * 100
k2 = min(A, key=err); print(f"miss in rupees over average sales: {err('MAIN'):.1f}% v {err(k2):.1f}% [{k2}]; wins {s.wins(C,'MAIN',k2)}/{len(C)}")
lg = lambda k: sum(abs(math.log(r["f"][k] / r["act"])) for r in C) / len(C) * 100
k3 = min(A, key=lg); print(f"miss in logs: {lg('MAIN'):.1f} v {lg(k3):.1f} [{k3}]")
no = [k for k in A if "|" not in k]; k4 = min(no, key=lambda k: s.avg(C, k)); print("plant stops ignored:", k4, f"{s.wins(C,'MAIN',k4)}/{len(C)} {s.avg(C,'MAIN'):.1f} v {s.avg(C,k4):.1f}; last 8 {s.wins(C[-8:],'MAIN',k4)}/8")
up = sum((r["f"]["MAIN"] > 0) and ((r["f"]["MAIN"] - p) * (r["act"] - p) > 0) for r in C for p in [r["f"]["A_yearago"]]); print("right direction against a year ago:", up, "of", len(C))
rev, U = s.load(); Q = ["2025Q4", "2026Q1", "2026Q2", "2026Q3"]
S = sum(rev[q][0] for q in Q); M = sum(U(q, 0) for q in Q); print(f"live: Rs {S/M:.1f} thousand per tractor made over the last four quarters; four-quarter sales Rs {S/1000:.0f}m")
for q in s.F["lined_up_on_22_December"]: pass
r8 = [rev[q][0] / U(q, 0) for q in rev]; print(f"sales per tractor by quarter, Rs thousand: {min(r8):.0f} to {max(r8):.0f}; steadiness: average change from quarter to quarter {100*st.mean(abs(b/a-1) for a,b in zip(r8,r8[1:])):.0f}%")
print("last eight, sales per tractor:", [f"{q} {rev[q][0]/U(q,0):.0f}" for q in list(rev)[-9:]])
import csv
u = {r["month"]: int(r["made"]) for r in csv.DictReader(open(s.H / "data/units.csv"))}; om = u["2026-10"] + u["2026-11"]
for d in (0, 1500, 2300, 3500): print(f"  if December makes {d}: Rs {S/M*(om+d)/1000:.0f}m")
s.F["public_stops"] = [x for x in s.F["public_stops"] if "search summary only" not in x["source"]]
C = [r for r in s.build(12) if r["lead"] >= 5 and not 2020 <= int(r["q"][:4]) <= 2023]; show("stops known only from search summaries left out", C)
L = C[-8:]; show("last 8, hardest picked on the last 8", L)
