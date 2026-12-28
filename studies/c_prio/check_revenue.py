"""Second reading of revenue.csv: against the year-ago columns of the next year's releases and the printed totals of nine months or a year, typed separately from other documents."""
import csv
r = {x["quarter"]: float(x["revenue"]) for x in csv.DictReader(open("revenue.csv"))}
AGO = {"2016Q1": 41.509, "2016Q2": 103.382, "2016Q3": 139.242, "2017Q2": 155.507, "2017Q3": 110.014, "2017Q4": 193.615, "2018Q1": 117.155, "2018Q2": 239.405, "2018Q3": 224.627, "2018Q4": 267.733,
       "2019Q4": 557.995, "2022Q1": 309.676, "2022Q2": 377.337, "2022Q3": 378.155, "2022Q4": 184.492, "2023Q1": 564.716, "2023Q2": 532.490, "2023Q3": 835.253, "2023Q4": 690.652,
       "2024Q1": 639.373, "2024Q2": 727.560, "2024Q3": 497.674, "2024Q4": 536.017, "2025Q1": 726.664, "2025Q2": 508.068, "2025Q3": 607.229}
for q, v in AGO.items(): print(q, "ok" if abs(r[q] - v) < .002 else f"DIFFERS {r[q]} {v}")
SUM = {("2016", 4): 397.871, ("2017", 4): 533.922, ("2018", 4): 848.920, ("2019", 4): 1644.346, ("2020", 4): 1904.185, ("2021", 4): 4396.003, ("2022", 4): 1249.659, ("2023", 4): 2623.111, ("2024", 4): 2400.624, ("2025", 4): 2484.372, ("2026", 3): 4298.282, ("2026", 2): 2654.476}
for (y, n), v in SUM.items():
    s = sum(r[f"{y}Q{i}"] for i in range(1, n + 1)); print(y, n, "quarters", "ok" if abs(s - v) < .005 else f"DIFFERS {s} {v}")
