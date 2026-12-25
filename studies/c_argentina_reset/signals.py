"""Official Argentine prices and peso rate by quarter. Writes signals.csv (derived totals only).
close_clp: Chilean pesos per Argentine peso, last BCRA quotation of the quarter; cpi_end: price index of the last month;
level_end = cpi_end x close_clp; level_avg = mean over the three months of (month's index x month's average rate);
rate_avg, cpi_avg: plain quarter averages; reset = level_end / level_end of the quarter before."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent
cpi = {d[:7]: v for d, v in json.load(open(H / "data/ipc.json", encoding="utf-8"))["data"]}
fx = {}
for y in range(2017, 2027):
    for r in json.load(open(H / f"data/fx/clp_{y}.json", encoding="utf-8"))["results"]:
        v = r["detalle"][0]["tipoCotizacion"]
        if v:
            fx[r["fecha"]] = 1 / v
rows, prev = [], None
for y in range(2017, 2027):
    for q in range(1, 5):
        ms = [f"{y}-{m:02d}" for m in range(3 * q - 2, 3 * q + 1)]
        if any(m not in cpi for m in ms):
            continue
        rate = {m: [v for d, v in fx.items() if d[:7] == m] for m in ms}
        avg = {m: sum(v) / len(v) for m, v in rate.items()}
        last = max(d for d in fx if d[:7] == ms[2])
        le = cpi[ms[2]] * fx[last]
        rows.append([f"{y}Q{q}", last, round(fx[last], 6), round(sum(avg.values()) / 3, 6), cpi[ms[2]], round(sum(cpi[m] for m in ms) / 3, 4),
                     round(le, 4), round(sum(cpi[m] * avg[m] for m in ms) / 3, 4), round(le / prev, 4) if prev else ""])
        prev = le
with open(H / "signals.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["quarter", "close_date", "close_clp", "rate_avg", "cpi_end", "cpi_avg", "level_end", "level_avg", "reset"])
    w.writerows(rows)
