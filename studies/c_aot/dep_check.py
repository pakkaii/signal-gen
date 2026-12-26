"""dep_check.py: written on 26 December 2026, AFTER the scores. The year-ago form on departing passengers alone (transfers left out), the last 8 quarters.
Departures: the yearly workbook of fiscal 2025 for quarters to September 2025, the dashboard (dashboard.csv) after that. Both leave transfers out; older workbooks do not, so they are not mixed in.
It is not known what the dashboard showed at the time, and the workbook came out in October 2025, so this is not a fair test. It only says why the form deserves a forward test."""
import csv, datetime as dt, pathlib, score as s
H = pathlib.Path(__file__).resolve().parent
dep = {p: (2 * float(r["intl_emb"]), 2 * float(r["dom_emb"])) for (p, w), r in s.emb.items() if w == "2025"}
E = {"1": "03-31", "2": "06-30", "3": "09-30", "4": "12-31"}
for r in csv.DictReader(open(H / "dashboard.csv", encoding="utf-8")):
    if "Q" in r["period"]: dep[dt.date.fromisoformat(r["period"][:4] + "-" + E[r["period"][5]])] = (2 * float(r["intl_departing"]), 2 * float(r["dom_departing"]))
res = []
for p in sorted(dep):
    k = 1e6 * s.R[p] / s.C(p, *dep[p]); b = s.pe(p, 4); line = f"{p}  revenue / (departures x charge) {k:.4f}"
    if b in dep:
        d = abs(s.R[b] * s.C(p, *dep[p]) / s.C(b, *dep[b]) / s.R[p] - 1) * 100; q = abs(s.R[b] * s.C(p) / s.C(b) / s.R[p] - 1) * 100
        res.append((d, q)); line += f"   miss: departures {d:.2f}%, all passengers (S2) {q:.2f}%"
    print(line)
n = len(res); print(f"{n} quarters: departures {sum(x[0] for x in res)/n:.2f}%, S2 {sum(x[1] for x in res)/n:.2f}%, departures closer in {sum(x[0] < x[1] for x in res)}")
