"""fx.py: writes fx_quarterly.csv, the plain average of the ECB's daily pounds-per-euro reference rate, turned into euros per pound."""
import csv, io, zipfile, collections
z = zipfile.ZipFile("data/eurofxref-hist-2026-12-23.zip")
q = collections.defaultdict(list)
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
    d, v = r["Date"], r.get("GBP", "N/A").strip()
    if d >= "2011" and v not in ("", "N/A"): q[f"{d[:4]}Q{(int(d[5:7]) - 1) // 3 + 1}"].append(float(v))
with open("fx_quarterly.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["period", "gbp_per_eur_avg", "eur_per_gbp", "days"])
    for p in sorted(q): a = sum(q[p]) / len(q[p]); w.writerow([p, round(a, 6), round(1 / a, 6), len(q[p])])
