"""Written after the score was seen: a few more forecasts without box office, to see whether a harder one was left out,
and the win count against every rival whose miss is close to the hardest."""
import sys
from score import *
mean = lambda v: sum(v) / len(v); CNT = [q for q in QS if q in R and RR[q]["target"] == "yes"]; F = {q: forecasts(q) for q in CNT}
for q in CNT:
    f = F[q]; ya, g = f["A2"], f["A3"] / f["A2"]
    f["E1"] = (f["A1"] + f["A2"] + f["A3"]) / 3; f["E2"] = ya * g ** .5; f["E3"] = (f["A1"] + f["A4"]) / 2; f["E4"] = (f["A5"] + f["A8"]) / 2; f["E5"] = (f["A1"] + f["A8"]) / 2; f["E6"] = (f["A1"] + f["A9"]) / 2
    f["E7"] = ya * (1 + (g - 1) * .25)
miss = lambda m, hs: 100 * mean([abs(F[h][m] / R[h] - 1) for h in hs]); w = lambda m, r, hs: sum(abs(F[h][m] - R[h]) < abs(F[h][r] - R[h]) for h in hs)
for n in ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "A5", "A7", "A6", "A3"]:
    print(n, f"{miss(n, CNT):.2f} / {miss(n, CNT[-8:]):.2f}", "| main", w("MAIN", n, CNT), w("MAIN", n, CNT[-8:]), "| N1", w("N1", n, CNT), w("N1", n, CNT[-8:]), "| N5", w("N5", n, CNT), w("N5", n, CNT[-8:]), "| N11", w("N11", n, CNT), w("N11", n, CNT[-8:]))
print("by era, miss main / A5 / A7 / N1 / N11: 2017-19", [round(miss(x, CNT[:11]), 2) for x in ("MAIN", "A5", "A7", "N1", "N11")], " 2024-26", [round(miss(x, CNT[11:]), 2) for x in ("MAIN", "A5", "A7", "N1", "N11")])
print("wins of main by era against A5, A7:", [(w("MAIN", a, CNT[:11]), w("MAIN", a, CNT[11:])) for a in ("A5", "A7")])
print("average signed miss:", {x: round(100 * mean([F[q][x] / R[q] - 1 for q in CNT]), 1) for x in ("MAIN", "N1", "N5", "N11")})
