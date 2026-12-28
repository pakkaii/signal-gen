"""Cheap check on 2017 and 2018 only (gate_rule.json). Figures: note 3 of the reports for H1 2018, 9M 2018 and the year 2018,
and the table of gas volumes in the same reports and in the preliminary report for 2018. Thousand lei; million cubic metres."""
import csv, io, statistics as st, zipfile, openpyxl
cum = {  # running totals: gas revenue (own + partners + bought abroad + bought at home), gas sold to the market + imported gas
 "2017": [(1155694, 1668.1 + 25.7), (1790405 + 61813 + 22404 + 19082, 2704.5 + 25.7), (2351534 + 94127 + 22404 + 20347, 3584.1 + 25.7), (3383231 + 129196 + 29280 + 22020, 5076.6 + 33.0)],
 "2018": [(None, 1561.3 + 83.0), (1961542 + 73190 + 79149 + 6699, 2692.7 + 82.5), (2676150 + 104937 + 146871 + 8861, 3640.3 + 139.2), (3845351 + 133073 + 205912 + 11015, 5075.2 + 181.4)]}
q2 = {"2017": 702426 + 33033 + 0 + 2551, "2018": 781009 + 35206 + 0 + 1834}
P = {}
for y, c in cum.items():
    r = [c[1][0] - q2[y], q2[y], c[2][0] - c[1][0], c[3][0] - c[2][0]]; v = [c[0][1]] + [c[i][1] - c[i - 1][1] for i in (1, 2, 3)]
    for i in range(4): P[f"{y}Q{i+1}"] = r[i] / v[i]; print(y, i + 1, r[i], round(v[i], 1), "lei per thousand m3:", round(r[i] / v[i], 1))
ws = openpyxl.load_workbook("../c_antofagasta/data/CMO-Historical-Data-Monthly.xlsx", read_only=True)["Monthly Prices"]
R = list(ws.iter_rows(values_only=True)); h = next(r for r in R[:8] if any(c and "Natural gas, Europe" in str(c) for c in r)); j = next(i for i, c in enumerate(h) if c and "Natural gas, Europe" in str(c))
g = {str(r[0]): r[j] for r in R if r[0] and "M" in str(r[0]) and isinstance(r[j], (int, float))}
fx = list(csv.DictReader(io.TextIOWrapper(zipfile.ZipFile("../c_agenus/data/eurofxref-hist-2026-12-23.zip").open("eurofxref-hist.csv"), encoding="utf8")))
usd = {}
for r in fx:
    if r["RON"] not in ("N/A", ""): usd.setdefault(r["Date"][:4] + "M" + r["Date"][5:7], []).append(float(r["RON"]) / float(r["USD"]))
M = {k: g[k] * st.mean(usd[k]) for k in g if k in usd}
Q = lambda q: st.mean(M[f"{q[:4]}M{3*int(q[-1])-i:02d}"] for i in range(3))
ks = [f"{y}Q{i}" for y in (2016, 2017, 2018) for i in range(1, 5)]
W = {k: Q(k) for k in ks}
t = ["2018Q1", "2018Q2", "2018Q3", "2018Q4"]; mv = lambda a, k, s=0: a[ks[ks.index(k) - s]] / a[ks[ks.index(k) - s - 1]] - 1
raw = [mv(P, k) for k in t]; av = lambda x: st.mean(abs(v) for v in x)
print("moves 2018 (last quarter to this one):", [f"{x:+.1%}" for x in raw], "average size", f"{av(raw):.1%}", "| the three inside 2018:", f"{av(raw[1:]):.1%}")
for s in (0, 1, 2):
    left = [(1 + mv(P, k)) / (1 + mv(W, k, s)) - 1 for k in t]; print(f"after World Bank gas in lei, {s} quarters late:", [f"{x:+.1%}" for x in left], f"{av(left):.1%}", "| inside 2018:", f"{av(left[1:]):.1%}")
left = [(1 + mv(P, k)) / (1 + mv(P, k, 4)) - 1 for k in t[1:]]; print("after last year's move of the same season (three moves):", [f"{x:+.1%}" for x in left], f"{av(left):.1%}")
print("from a year ago:", [f"{P[k]/P[ks[ks.index(k)-4]]-1:+.1%}" for k in t])
