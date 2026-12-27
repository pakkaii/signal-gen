"""Compares the tonnes sold in the production reports with the sales tables of the accounts (all mines together)."""
import csv, pathlib, re, sys
from look_tables import text
H = pathlib.Path(__file__).resolve().parent
S = {}
for r in csv.DictReader(open(H / "tonnes.csv", encoding="utf-8")):
    if r["report"] == r["half"]: S[r["half"], r["metal"]] = S.get((r["half"], r["metal"]), 0) + float(r["sold"])
A = {}
for y in range(2013, 2027):
    for x in ("H1", "FY"):
        n = f"r_{y}{x}"
        if not (H / f"data/docs/{n}.pdf").exists(): continue
        L = text(n); i = next(i for i, l in enumerate(L) if re.search(r"PAYABLE METAL IN PRODUCTS? SOLD", l))
        one = {m.group(1).lower(): float(m.group(2).replace(",", "")) for l in L[i:i + 11] if (m := re.match(r"\s*(Copper|Zinc|Lead|Gold|Silver|Molybdenum)\s*\((?:tonnes|ounces)\)\s+([\d,]+)", l))}
        if not one:
            head = re.findall("COPPER|ZINC|LEAD|GOLD|SILVER|MOLYBDENUM", L[i]); t = next(l for l in L[i:i + 13] if re.match(r"\s*Total", l))
            one = dict(zip([h.lower() for h in head], [float(v.replace(",", "")) for v in re.findall(r"\d[\d,]*", re.sub(r"^\D+", "", t))]))
        A[f"{y}{x}"] = one
bad = 0
for y in range(2013, 2027):
    for m in ("copper", "zinc", "lead", "gold", "silver", "molybdenum"):
        a = A.get(f"{y}H1", {}).get(m); b = A.get(f"{y}FY", {}).get(m)
        for h, v in ((f"{y}H1", a), (f"{y}H2", b - a if a is not None and b is not None else None)):
            r = S.get((h, m), 0)
            if v and abs(r / v - 1) > .01: bad += 1; print(f"{h} {m:10s} report {r:12,.0f}  accounts {v:12,.0f}  {100*(r/v-1):6.1f}%")
print("differences above 1%:", bad)
