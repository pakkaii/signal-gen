"""live.py: the forecast for Yamato's October to December 2026, with the frozen formula."""
import datetime as dt, statistics as st
import score as s
t = dt.date(2026, 12, 31); f = s.forecasts(t); p = s.shift(t, -1)
print("Nucor partner line US$m", s.N[t], "| yen per dollar", round(s.FX[t], 2), "| product, million yen", round(s.N[t] * s.FX[t]), "| filed", s.FILED[t], "| forecast day", f["day"])
print("bridge", round(f["MAIN"] - s.N[t] * s.FX[t]), "| remainders last four", [round(s.E[s.shift(t, -i)][0] - s.N[s.shift(t, -i)] * s.FX[s.shift(t, -i)]) for i in range(1, 5)])
print({k: round(v) for k, v in f.items() if k != "day" and v is not None})
C = [q for q in sorted(s.E) if q in s.OWN and s.forecasts(q) and q >= dt.date(2015, 3, 31) and not 2020 <= q.year <= 2023]
R = sorted(abs(s.forecasts(q)["MAIN"] - s.E[q][0]) for q in C if q.year >= 2024)
print("misses since 2024, sorted:", [round(r) for r in R])
print("ordinary profit", round(f["MAIN"] + s.ORD[p][0] - s.E[p][0]))
