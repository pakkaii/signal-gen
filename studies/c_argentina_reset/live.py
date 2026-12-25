"""Provisional forecast for October to December 2026: last BCRA rate in hand and prices to November; December prices assumed +1.5% like November."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent
S = {r["quarter"]: r for r in csv.DictReader(open(H / "signals.csv"))}
F = {r["quarter"]: r for r in csv.DictReader(open(H / "figures.csv", encoding="utf-8"))}
lv = {q: float(r["level_end"]) for q, r in S.items()}
Y = {q: float(r["argentina_ytd"]) for q, r in F.items()}
seg = {q: float(r["segment_quarter"]) for q, r in F.items()}
rate = max((r["fecha"], 1 / r["detalle"][0]["tipoCotizacion"]) for r in json.load(open(H / "data/fx/clp_2026.json"))["results"])
cpi = dict(json.load(open(H / "data/ipc.json"))["data"])["2026-10-01"] * 1.015 * 1.015      # November +1.5% (INDEC, 15 December 2026)
L = cpi * rate[1]
own = Y["2025Q4"] / lv["2025Q4"] - Y["2025Q3"] / lv["2025Q3"]
g = (Y["2026Q3"] / lv["2026Q3"]) / (Y["2025Q3"] / lv["2025Q3"])
own1 = lambda q, p: Y[q] / lv[q] - Y[p] / lv[p]
g2 = own1("2026Q3", "2026Q2") / own1("2025Q3", "2025Q2")
A = lambda q, p: Y[q] - Y[p]
rest = lambda q, p: seg[q] - A(q, p)
R = rest("2025Q4", "2025Q3") * min(2, max(.5, rest("2026Q3", "2026Q2") / rest("2025Q3", "2025Q2")))
reset = L / lv["2026Q3"]
claw = Y["2026Q3"] * (reset - 1)
print("rate", rate, "reset", round(reset, 4), "rewriting", round(claw), "other countries", round(R))
for n, k in (("MAIN", g), ("V1", 1), ("V2", g2)):
    print(n, "growth", round(k, 3), "forecast", round(claw + own * k * L + R))
print("rivals: last quarter", seg["2026Q3"], "| year ago", seg["2025Q4"], "| mean of last two fourth quarters", (seg["2025Q4"] + seg["2024Q4"]) / 2)
