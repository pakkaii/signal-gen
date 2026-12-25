"""Builds figures.csv: segment sales typed from each quarter's own release, Argentina from the accounts (geo.json), with checks."""
import csv, json, pathlib
import get_ccu as g
H = pathlib.Path(__file__).resolve().parent
geo = {q: v for q, v in json.load(open(H / "data/geo.json")).items()}
# quarter: (segment quarter, segment year to date printed or None, release date, note)
S = {"2017Q1": (113104, 113104, "2017-05-10", ""), "2017Q2": (84935, 198039, "", "accounts, segment note; release link dead"),
 "2017Q3": (106685, 304724, "2017-11-08", ""), "2017Q4": (155593, 460317, "", "year minus nine months, accounts; same figure as comparison in the 4Q18 release"),
 "2018Q1": (131155, 131155, "", "accounts, segment note; release link dead"), "2018Q2": (94605, 225760, "", "accounts, segment note; release link dead"),
 "2018Q3": (86281, 312042, "2018-11-07", ""), "2018Q4": (171884, 483926, "2019-02-27", "as reported; the release also shows 149,216 without IAS 29"),
 "2019Q1": (121148, 121148, "2019-05-08", ""), "2019Q2": (92608, 213757, "2019-08-07", ""), "2019Q3": (72144, 285901, "2019-11-06", ""),
 "2019Q4": (178586, 464487, "2020-02-26", ""), "2020Q1": (124542, 124542, "2020-05-06", ""), "2020Q2": (60638, 185180, "2020-08-05", ""),
 "2020Q3": (89637, 274817, "2020-11-04", ""), "2020Q4": (128012, 402829, "2021-02-22", ""), "2021Q1": (124662, 124662, "2021-05-05", ""),
 "2021Q2": (95900, 220562, "2021-08-04", ""), "2021Q3": (185199, 405761, "2021-11-03", ""), "2021Q4": (272146, 677945, "2022-02-23", ""),
 "2022Q1": (188548, 188548, "2022-05-04", ""), "2022Q2": (163889, 352437, "2022-08-03", "comparison column of 2Q23; year to date as first printed"),
 "2022Q3": (232995, 585432, "2022-11-08", ""), "2022Q4": (197131, 782563, "2023-02-28", ""), "2023Q1": (197387, 197387, "2023-05-10", ""),
 "2023Q2": (142512, 339899, "2023-08-09", ""), "2023Q3": (227379, 567277, "2023-11-08", "accounts, segment note; tables of the release are missing in the file"),
 "2023Q4": (19207, 586484, "2024-02-27", ""), "2024Q1": (194254, 194254, "2024-05-08", ""), "2024Q2": (111002, 305255, "2024-08-07", ""),
 "2024Q3": (177834, 483089, "2024-11-06", ""), "2024Q4": (367029, 850118, "2025-02-25", ""), "2025Q1": (256030, 256030, "2025-05-07", ""),
 "2025Q2": (128328, 384357, "2025-08-06", ""), "2025Q3": (161979, 546337, "2025-11-05", ""), "2025Q4": (233959, 780296, "2026-02-24", ""),
 "2026Q1": (238980, 238980, "2026-05-06", ""), "2026Q2": (148452, 387431, "2026-08-04", ""), "2026Q3": (247446, 634877, "2026-11-03", "")}
A = {q: v["Argentina"][0] / 1000 for q, v in geo.items()}
for q in ("2022Q1", "2022Q2", "2022Q3"):                     # amendment A2: comparison column of the 2023 accounts
    A[q] = geo["2023" + q[4:]]["Argentina"][1] / 1000
rows, run = [], 0
for q, (s, y, d, n) in S.items():
    run = s if q[5] == "1" else run + s
    if abs(run - y) > 2:
        print("sum differs", q, run, y)
    src = g.url(g.PR[q]) if q in g.PR and "dead" not in n and "accounts" not in n else g.url(g.FS[q])
    fq = q if q in g.FS else "2023" + q[4:]
    rows.append([q, s, y, round(A[q], 3), d, src, g.url(g.FS[fq]), geo[fq]["page"], n])
    run = y
with open(H / "figures.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["quarter", "segment_quarter", "segment_ytd", "argentina_ytd", "release_date", "segment_source", "argentina_source", "argentina_page", "note"])
    w.writerows(rows)
print(len(rows), "rows")
