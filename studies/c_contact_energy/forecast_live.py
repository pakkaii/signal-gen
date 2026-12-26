"""Part-period look at July to December 2026 from the November 2026 report (five months). Local only; not a saved forecast."""
from extract import grab
g = grab("2026-11", "new"); S = []
for j in (-2, -1):
    v = {k: x[1][j] for k, x in g.items()}; a = v["acquired"] + v.get("ppa", 0)
    assert abs(v["output"] - v["spot_sales"] - a) <= 3 and abs(v["mm"] + v["gas"] - v["sales"]) <= 2
    S.append(((v["netback"] - v["energy_cost"]) * v["sales"] + (v["contracted"] + v["steam"]) * v["net_rev"] - v["output"] * v["unit_cost"] + (v["spot_sales"] + a) * v["gwap"] - v["exposed"] * v["lwap"]) / 1000)
print("five months, sum of the table, NZ$ m: this year", round(S[0]), " a year earlier", round(S[1]), " change", round(S[0] - S[1]))
