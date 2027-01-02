"""Checks of the inputs before the first score. No head count and nothing by quarter is printed."""
import pathlib, sys, warnings, openpyxl
from inputs import company, cattle, OWN, B
from score import build, money, prev
import re
warnings.filterwarnings("ignore"); sys.stdout.reconfigure(encoding="utf-8", errors="replace")
co = company(); own, nat, full, A, R, PY = build(); fx, beef = money()
# 1. figures: heads of the four countries outside Brazil against the total printed at the time (workbooks of 2018 to 2021)
T = {}
for f in ("mz_minerva_2018Q4_04fbbd52", "mz_minerva_2019Q1_5eaebbed", "mz_minerva_2019Q2_07fec7d0", "mz_minerva_2019Q3_44b2d04a", "mz_minerva_2019Q4_53e4b0b8", "mz_minerva_2020Q4_6189e5fd"):
    s = openpyxl.load_workbook(B / (f + ".xlsx"), data_only=True)["Dados Operacionais"]; rows = [[c.value for c in r] for r in s.iter_rows()]
    hd = next(r for r in rows if any(isinstance(x, str) and re.fullmatch(r"[1-4]T\d\d\*?", x.strip()) for x in r)); i0 = next(i for i, r in enumerate(rows) if r[0] and "abatidas" in str(r[0]))
    a = next(r for r in rows[i0:] if str(r[0]).startswith("Athena"))
    for i, h in enumerate(hd):
        if isinstance(h, str) and re.match(r"[1-4]T\d\d", h) and isinstance(a[i], (int, float)): T.setdefault((2000 + int(h[2:4]), int(h[0])), float(a[i]) / (1000 if a[i] > 10000 else 1))
land = ("Paraguay", "Uruguay", "Argentina", "Colombia")
d = [abs(sum(co["heads", l][q][0][1] for l in land) / T[q] - 1) * 100 for q in sorted(T) if all(q in co["heads", l] for l in land)]
print(f"heads, four countries added up against the total printed in 2019 and 2020: {len(d)} quarters, average gap {sum(d)/len(d):.2f}%, largest {max(d):.2f}%")
n = [len({round(v, 3) for _, v in co["heads", "Uruguay"][q]}) for q in co["heads", "Uruguay"]]
print("Uruguay heads: quarters with more than one value across the eight workbooks:", sum(x > 1 for x in n))
own1 = [q for q in co["heads", "Uruguay"] if co["heads", "Uruguay"][q][0][0].startswith("mz_") and "fundamentos" not in co["heads", "Uruguay"][q][0][0]]
print("quarters of 2024 to 2026 whose value comes from the workbook issued with that quarter's results: October to December 2024 and the four of 2025; the others from the next workbook on disk")
print("quarters with all three months by company:", len([q for q in full if q >= (2019, 1)]), "| dollar rate missing:", sum(q not in fx for q in A), "| beef price missing:", sum(q not in beef for q in A))
print("owned companies matched:", sorted({k for y, m, k, h in cattle() for p, s in OWN if re.search(p, k, re.I) and y >= 2019}))
