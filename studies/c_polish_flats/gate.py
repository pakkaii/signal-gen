"""Gate, run before any revenue was lined up: quarters with an early notice (5 days or more before the results), per company."""
import csv, datetime as dt, statistics as st
from showlist import items
import re
D = dt.date.fromisoformat
LK = """2016Q1 2016-05-11 2016Q2 2016-08-11 2016Q3 2016-11-09 2016Q4 2017-03-22 2017Q1 2017-05-17 2017Q2 2017-08-09 2017Q3 2017-11-08
2017Q4 2018-03-28 2018Q1 2018-05-16 2018Q2 2018-08-08 2018Q3 2018-11-14 2018Q4 2019-03-27 2019Q1 2019-05-15 2019Q2 2019-08-28
2019Q3 2019-11-20 2019Q4 2020-03-25 2024Q1 2024-05-09 2024Q2 2024-09-18 2024Q3 2024-11-13 2024Q4 2025-03-21 2025Q1 2025-05-21
2025Q2 2025-09-17 2025Q3 2025-11-13 2025Q4 2026-03-25 2026Q1 2026-05-20 2026Q2 2026-09-23 2026Q3 2026-11-16"""
AT = """2016Q3 2016-11-15 2016Q4 2017-03-22 2017Q1 2017-05-16 2017Q2 2017-09-06 2017Q3 2017-11-22 2017Q4 2018-03-20 2018Q1 2018-05-22 2018Q2 2018-09-05
2018Q3 2018-11-21 2018Q4 2019-03-20 2019Q2 2019-09-05 2019Q3 2019-11-20 2019Q4 2020-03-20 2024Q1 2024-05-17 2024Q2 2024-09-05
2024Q3 2024-11-14 2024Q4 2025-03-20 2025Q1 2025-05-15 2025Q2 2025-09-04 2025Q3 2025-11-13 2025Q4 2026-03-26 2026Q1 2026-05-14 2026Q2 2026-09-10 2026Q3 2026-11-12"""
DV = """2016Q2 2016-08-30 2016Q4 2017-03-20 2017Q1 2017-05-15 2017Q2 2017-09-12 2017Q3 2017-11-13 2017Q4 2018-03-21 2018Q1 2018-05-15
2018Q2 2018-09-07 2018Q3 2018-11-16 2019Q1 2019-05-15 2024Q1 2024-05-24 2024Q2 2024-09-12 2024Q3 2024-11-21 2024Q4 2025-04-04
2025Q1 2025-05-22 2025Q2 2025-09-12 2025Q3 2025-11-20 2025Q4 2026-04-03 2026Q1 2026-05-21 2026Q2 2026-09-11 2026Q3 2026-11-19"""
n = {}
for r in csv.DictReader(open("data/counts_hand.csv", encoding="utf8")):
    if r["kind"] != "notice": continue
    ref = r["ref"]
    if ref.isdigit(): d = next(i[0][:10] for t in ("ATAL", "DVL") for i in items(t) if f"/a/{ref}," in i[1])
    else: d = re.search(r'published_time" content="([0-9-]{10})', open(ref, encoding="utf8", errors="replace").read()).group(1)
    n.setdefault((r["company"], r["last"]), []).append(d)
for r in csv.DictReader(open("data/counts_lokum.csv", encoding="utf8")):
    if r["kind"] == "notice": n.setdefault(("lokum", r["quarter"]), []).append(r["printed"])
for c, s in (("lokum", LK), ("atal", AT), ("develia", DV)):
    v = s.split(); lead = {}
    for q, d in zip(v[::2], v[1::2]):
        ok = [x for x in n.get((c, q), []) if (D(d) - D(x)).days >= 5]
        if ok: lead[q] = (D(d) - D(max(ok))).days
    print(f"{c}: {len(lead)} quarters outside 2020 to 2023 with a notice 5 days or more ahead; lead {min(lead.values())} to {max(lead.values())} days, median {st.median(lead.values())}")
    print("   ", " ".join(lead))
