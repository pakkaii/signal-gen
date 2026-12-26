"""VA files only (no company figure): in which month of a quarter are the arms' loans guaranteed? Fixes the lag used in frozen_choices.json."""
import csv
K = ("NVR", "MHO", "CCS", "PHM", "DHI", "TMHC", "all_lenders")
r = {x["period"]: x for x in csv.DictReader(open("va_counts.csv", encoding="utf8")) if "-" in x["period"] and x["period"] < "2025"}
for k in K:
    s = [sum(int(x[k] or 0) for p, x in r.items() if (int(p[5:]) - 1) % 3 == m) for m in range(3)]
    print(f"{k:12s} share of a quarter's loans by month:", " ".join(f"{v / sum(s):.1%}" for v in s))
m = {}
for p, x in r.items(): m.setdefault(int(p[5:]), []).append(sum(int(x[k] or 0) for k in K[:-1]) / int(x["all_lenders"]))
print("six arms' share of all VA purchase loans, by month of the year, relative to the mean:")
a = sum(sum(v) / len(v) for v in m.values()) / len(m); print(" ".join(f"{k}:{sum(v) / len(v) / a:.2f}" for k, v in sorted(m.items())))
