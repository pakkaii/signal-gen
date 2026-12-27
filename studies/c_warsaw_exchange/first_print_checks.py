"""Second part of the first-print check: half-year tables read on Quartr (data/quartr_half_years.csv, local) and the comparison
columns of the 2025 reports, against the workbook. Prints equal / different only."""
import csv
import pathlib
import re

from make_revenue import LABEL, W, fmt, pages

H = pathlib.Path(__file__).resolve().parent
for r in csv.DictReader(open(H / "data" / "quartr_half_years.csv", encoding="utf-8")):
    y = r["half_year"][:4]
    s = {k: round(sum(W[f"{y}Q{j}"][k] for j in (1, 2))) for k in ("shares", "power_spot", "gas_spot", "certs", "other", "trading", "settlement", "power", "gas")}
    print(r["half_year"], "document", r["document"], {k: "equal" if abs(int(r[k]) - v) <= 1 else f"DIFFERENT {100 * (v / int(r[k]) - 1):+.2f}%" for k, v in s.items()})
for q, ref, kind in (("2025Q1", ["2024Q1"], "2024Q1"), ("2025Q3", ["2024Q3"], "2024Q3"), ("2025Q3", ["2024Q1", "2024Q2", "2024Q3"], "nine months 2024"),
                     ("2026Q1", ["2025Q1"], "2025Q1"), ("2026Q3", ["2025Q1", "2025Q2", "2025Q3"], "nine months 2025"), ("2025Q3", ["2025Q1", "2025Q2", "2025Q3"], "nine months 2025, own report"),
                     ("2026Q3", ["2026Q1", "2026Q2", "2026Q3"], "nine months 2026")):
    ps, res = pages(H / "data" / "reports" / f"{q}.pdf"), {}
    for name, lab in LABEL.items():
        v = {fmt(sum(W[x][name] for x in ref) + e).replace(" ", "") for e in (-1, 0, 1)}
        res[name] = "equal" if any(any(x in m[1] for x in v) for _, t in ps for m in re.finditer(lab + r"(\d+)", t)) else "NO"
    print(f"{kind} as printed in the {q} report:", res)
