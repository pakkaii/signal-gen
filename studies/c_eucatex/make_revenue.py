"""make_revenue.py: turns the figures read off the accounts (data/raw.csv, local) into data/revenue.csv, with sum checks. Prints no figure."""
import csv, hashlib, pathlib
H = pathlib.Path(__file__).resolve().parent
raw = {r["period"]: r for r in csv.DictReader(open(H / "data/raw.csv"))}
o, p = ({k: float(r[c]) for k, r in raw.items() if r[c]} for c in ("own", "prior"))
R, how = {}, {}
for y in (2018, 2019, 2023, 2024, 2025, 2026):
    for a, s in ((p, y - 1), (o, y)):
        for q in (1, 2, 3):
            if f"{y}Q{q}" in a and f"{s}Q{q}" not in R: R[f"{s}Q{q}"] = a[f"{y}Q{q}"]; how[f"{s}Q{q}"] = "first print" if a is o else "comparative"
        if f"{y}FY" in a and f"{y}M9" in a and f"{s}Q4" not in R: R[f"{s}Q4"] = a[f"{y}FY"] - a[f"{y}M9"]; how[f"{s}Q4"] = "year less nine months" + ("" if a is o else ", comparative")
        t = [a.get(f"{y}Q{q}") for q in (1, 2, 3)]
        if None not in t and f"{y}M9" in a and abs(sum(t) - a[f"{y}M9"]) > 3: print("nine months do not add up:", s, "own" if a is o else "comparative")
with open(H / "data/revenue.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["quarter", "export_kbrl", "how"])
    for q in sorted(R): w.writerow([q, R[q], how[q]])
for q in (f"{y}Q{i}" for y in (2018, 2023, 2024, 2025) for i in (1, 2, 3)):                # restated the next year?
    n = f"{int(q[:4]) + 1}{q[4:]}"
    if q in o and n in p and o[q] != p[n]: print("restated a year later:", q)
print(len(R), "quarters:", " ".join(sorted(R)))
print("sha256", hashlib.sha256((H / "data/revenue.csv").read_bytes().replace(b"\r\n", b"\n")).hexdigest())
with open(H / "data/revenue_asprinted.csv", "w", newline="") as f:                          # Q1 2024 as first printed (twice too high)
    w = csv.writer(f); w.writerow(["quarter", "export_kbrl", "how"])
    for q in sorted(R): w.writerow([q, p["2025Q1"] if q == "2024Q1" else R[q], how[q]])
