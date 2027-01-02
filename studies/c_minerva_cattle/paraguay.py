"""SENACSA open data: head of cattle in export plants, national, by month. Saves quarters locally, prints checks only."""
import csv, json, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = pathlib.Path(__file__).resolve().parent / "data"
M = {n: i + 1 for i, n in enumerate("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())}; M["setiembre"] = 9
n = lambda s: float(s.replace(",", "").strip())
Q = {}
for y in (2023, 2024, 2025, 2026):
    R = list(csv.reader(open(D / f"sen/py_{y}.csv", encoding="utf-8")))
    c = next(i for i, h in enumerate(R[0]) if h.strip().upper().startswith("TOTAL")); parts = [i for i, h in enumerate(R[0]) if h.strip().upper().startswith(("NOVILLO", "TORO", "VACA", "VAQUILLA"))]
    got, bad = {}, 0
    for r in R[1:]:
        k = next((x.strip().lower() for x in r[:2] if x.strip()), "")
        if k == "total": tot = n(r[c]); break
        if k in M: got[M[k]] = n(r[c]); bad += abs(sum(n(r[i]) for i in parts) - n(r[c])) > 1
    print(y, "months", len(got), "| rows whose classes do not add up:", bad, f"| months against the year's own total: {100*(sum(got.values())/tot-1):.2f}%")
    for q in range(1, 5):
        ms = range(3 * q - 2, 3 * q + 1)
        if all(m in got for m in ms) and (y, q) <= (2026, 3): Q[f"{y}Q{q}"] = sum(got[m] for m in ms)
json.dump(Q, open(D / "paraguay_national.json", "w")); print("quarters saved locally:", len(Q))
