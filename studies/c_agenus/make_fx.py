"""Average dollars per pound by calendar quarter: ECB daily reference rates, dollars per euro over pounds per euro, simple average of days."""
import csv, io, pathlib, zipfile
H = pathlib.Path(__file__).resolve().parent; z = zipfile.ZipFile(H / "data/eurofxref-hist-2026-12-23.zip"); A = {}
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
    r = {k.strip(): v for k, v in r.items() if k}; y, m = r["Date"][:4], int(r["Date"][5:7])
    if y >= "2017": A.setdefault(f"{y}Q{(m + 2) // 3}", []).append(float(r["USD"]) / float(r["GBP"]))
with open(H / "fx.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["quarter", "usd_per_gbp", "days"]); [w.writerow([q, round(sum(v) / len(v), 5), len(v)]) for q, v in sorted(A.items())]
