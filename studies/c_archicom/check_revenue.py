"""Does the revenue used stand in the company's own first prints? No figure is typed here: the expected running total is worked out
from data/revenue.csv and looked for in the saved page (exchange report page, or press copy by its number)."""
import csv, glob, re
from text import plain
R = {r["quarter"]: float(r["revenue"]) for r in csv.DictReader(open("data/revenue.csv", encoding="utf8"))}
tot = lambda y, a, b: sum(R[f"{y}Q{i}"] for i in range(a, b + 1))
W = [("p_*_254240", 2015, 1, 4), ("p_*_256649", 2016, 1, 1), ("p_*_264097", 2016, 1, 2), ("p_*_268903", 2016, 1, 3), ("p_*_278488", 2016, 1, 4), ("p_*_282718", 2017, 1, 1),
     ("p_*_290472", 2017, 1, 2), ("p_*_296290", 2017, 1, 3), ("br_12065", 2016, 3, 3), ("br_12065", 2016, 1, 3), ("br_28212", 2017, 3, 3), ("br_28212", 2017, 1, 3), ("br_49480", 2018, 1, 1),
     ("br_78783", 2017, 1, 4), ("br_78783", 2018, 1, 4), ("br_89080", 2019, 1, 4), ("br_124598", 2022, 1, 4), ("br_124598", 2023, 1, 4), ("br_137070", 2025, 1, 1), ("br_139659", 2025, 1, 2),
     ("br_141591", 2025, 1, 3), ("br_145030", 2025, 1, 4), ("br_147733", 2026, 1, 1), ("br_149266", 2026, 1, 2)]
ok, no = 0, []
for f, y, a, b in W:
    p = glob.glob(f"data/{'gpw' if f[0] == 'p' else 'br'}/{f}.html")
    if not p: no.append(f + " not saved"); continue
    t, v = re.sub(r"\s+", " ", plain(p[0])), tot(y, a, b)
    forms = [f"{round(v * 1000):,}".replace(",", " ")] if f[0] == "p" else [s for d in (2, 1) for s in (f"{v:.{d}f}".replace(".", ","), f"{v:,.{d}f}".replace(",", " ").replace(".", ","))]
    if any(re.search(r"(?<!\d)" + re.escape(s) + r"(?!\d)", t) for s in forms): ok += 1
    else: no.append(f"{f} {y} Q{a}-Q{b}")
print(f"{ok} of {len(W)} totals found in first prints; not found:", no)
