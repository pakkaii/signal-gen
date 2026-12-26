"""Checks named beforehand, plus a few written before the first score was seen: price check, restated base,
sampling, direction, and whether the share points the right way. Run after score.py."""
import csv, sys, score as z
from score import *
mean = lambda v: sum(v) / len(v)
CNT = [q for q in QS if q in R and RR[q]["target"] == "yes"]; F = {q: forecasts(q) for q in CNT}
miss = lambda m, hs, F=F: 100 * mean([abs(F[h][m] / R[h] - 1) for h in hs]); win = lambda m, r, hs, F=F: sum(abs(F[h][m] - R[h]) < abs(F[h][r] - R[h]) for h in hs)
A = [n for n in F[CNT[0]] if n[0] == "A"]; Ns = [n for n in F[CNT[0]] if n[0] == "N"]; best = lambda X, hs, F=F: min(X, key=lambda n: miss(n, hs, F))
line = lambda t, hs, F=F: print(f"{t}: {len(hs)} quarters | A {best(A, hs, F)} {win('MAIN', best(A, hs, F), hs, F)} wins, {miss('MAIN', hs, F):.2f} against {miss(best(A, hs, F), hs, F):.2f} | B {best(Ns, hs, F)} {win('MAIN', best(Ns, hs, F), hs, F)} wins, against {miss(best(Ns, hs, F), hs, F):.2f} | N1 {win('MAIN', 'N1', hs, F)} wins, against {miss('N1', hs, F):.2f}")
line("as scored", CNT)
print("\nprice check: growth of the KOBIS national average price against CGV's printed price"); mark = []
for r in rd("price.csv"):
    q, y = r["quarter"], back(r["quarter"], 4); k = 100 * (won(q) / tix(q) / (won(y) / tix(y)) - 1); g = k - float(r["cgv_price_growth_pct"]); mark += [q] if abs(g) > 3 else []
    print(f"  {q} KOBIS {k:+.1f}  CGV {float(r['cgv_price_growth_pct']):+.1f}  gap {g:+.1f}{'  MARKED' if abs(g) > 3 else ''}")
line("without marked quarters", [q for q in CNT if q not in mark])
z.R["2018Q4"] = 2433.0; line("2018Q4 restated to 2,433", CNT, {q: forecasts(q) for q in CNT}); z.R["2018Q4"] = 2512.0
print("\nsampling: main formula with Fridays only, Saturdays only")
rows = rd("data/days.csv"); keep = dict(z.DAY)
for wd, t in ((4, "Fridays only"), (5, "Saturdays only")):
    z.DAY.clear()
    for r in rows:
        if dt.date.fromisoformat(r["day"]).weekday() == wd: z.DAY.setdefault(r["day"][:7], []).append((float(r["cgv_own"]), float(r["cgv_all"]), float(r["all"])))
    line("  " + t, CNT, {q: forecasts(q) for q in CNT})
z.DAY.clear(); z.DAY.update(keep)
print("\nshare: does its move point the way of N1's error?"); ok = 0; xs, ys = [], []
for q in CNT:
    s = 100 * (F[q]["MAIN"] / F[q]["N1"] - 1); e = 100 * (R[q] / F[q]["N1"] - 1); xs.append(s); ys.append(e); ok += s * e > 0; print(f"  {q} share {s:+.1f}  needed {e:+.1f}")
mx, my = mean(xs), mean(ys); c = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / (sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)) ** .5
print(f"  right side {ok} of {len(CNT)}, correlation {c:.2f}")
print("\ndirection against a year ago: main", sum((F[q]["MAIN"] - R[back(q, 4)]) * (R[q] - R[back(q, 4)]) > 0 for q in CNT), "of", len(CNT), "| against", best(A, CNT), "'s forecast:", sum((F[q]["MAIN"] - F[q][best(A, CNT)]) * (R[q] - F[q][best(A, CNT)]) > 0 for q in CNT))
print("average signed miss, main:", f"{100*mean([F[q]['MAIN']/R[q]-1 for q in CNT]):+.2f}", "last 8:", f"{100*mean([F[q]['MAIN']/R[q]-1 for q in CNT[-8:]]):+.2f}", "| N1:", f"{100*mean([F[q]['N1']/R[q]-1 for q in CNT]):+.2f}")
print("own-site share of all showings, percent:", ", ".join(f"{q} {100*share(qm(q),0):.1f}/{100*share(qm(q),1):.1f}" for q in QS if all(DAY.get(m) for m in qm(q))))
