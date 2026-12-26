"""Forecasts for October to December 2026 on KOBIS data to 25 December, if the last six days keep December's yearly change."""
import score as z
from score import *
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_live_calc_1.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
r = D25["2026"] / D25["2025"]; z.W["2026-12"] = (z.W["2025-12"][0] * r, z.W["2025-12"][1] * r)
for x in rd("data/live/days_live.csv"):
    if x["day"] > "2026-09-30": z.DAY.setdefault(x["day"][:7], []).append((float(x["cgv_own"]), float(x["cgv_all"]), float(x["all"])))
q = "2026Q4"; f = forecasts(q); y = back(q, 4)
print("months, growth %:", {m: round(100 * (W[m][0] / W[m.replace("2026", "2025")][0] - 1), 1) for m in qm(q)}, "quarter", round(100 * (won(q) / won(y) - 1), 1), "share growth", round(100 * (S(q) / S(y) / (won(q) / won(y)) - 1), 1))
print({k: round(f[k]) for k in ("MAIN", "S1", "S2", "N1", "N5", "N11", "A1", "A2", "A3", "A5", "A7")}, "year ago", R[y])
l, l4 = back(q), back(q, 5); print("last quarter's gap of N5:", round(R[l] / (R[l4] * (1 / 3 + 2 / 3 * won(l) / won(l4))), 3))
