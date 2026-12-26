"""Quarterly fuel prices from the energy commission's weekly file. Writes prices.csv (our own quarterly averages, pesos per litre)."""
import csv, datetime as dt, pathlib
import openpyxl
HERE = pathlib.Path(__file__).resolve().parent

def weeks():
    wb = openpyxl.load_workbook(HERE / "data/cne/margen_rm.xlsx", read_only=True, data_only=True)
    out = {}
    for r in wb["Serie Histórica"].iter_rows(values_only=True):
        if isinstance(r[1], dt.datetime):
            n = lambda x: float(x) if isinstance(x, (int, float)) else None
            out[r[1].date()] = dict(par_g=n(r[3]), par_d=n(r[5]), g=[n(x) for x in r[7:10]], d=n(r[11]))
    return out

def quarter(d):
    return f"{d.year}Q{(d.month - 1) // 3 + 1}"

def table(w=0.4, drop=0):
    """{quarter: (station basket, parity basket, weeks used, weeks in quarter)}; drop = last weeks left out."""
    q = {}
    for d, r in sorted(weeks().items()):
        q.setdefault(quarter(d), []).append(r)
    out = {}
    for k, rows in q.items():
        n = len(rows)
        rows = rows[:n - drop] if drop else rows
        st = [w * sum(r["g"]) / 3 + (1 - w) * r["d"] for r in rows if None not in r["g"] and r["d"] is not None]
        pa = [w * r["par_g"] + (1 - w) * r["par_d"] for r in rows if r["par_g"] is not None and r["par_d"] is not None]
        if len(st) >= 0.75 * len(rows) and len(pa) >= 0.75 * len(rows):
            out[k] = (sum(st) / len(st), sum(pa) / len(pa), len(st), n)
    return out

if __name__ == "__main__":
    t = table()
    with open(HERE / "prices.csv", "w", newline="", encoding="utf-8") as f:
        c = csv.writer(f); c.writerow(["quarter", "station_basket_pesos_per_litre", "refinery_parity_basket_pesos_per_litre", "weeks_used", "weeks_in_file"])
        for k in sorted(t):
            if k >= "2012Q1":
                c.writerow([k, round(t[k][0], 2), round(t[k][1], 2), t[k][2], t[k][3]])
    print(len(t), min(t), max(t), "quarters missing since 2012:", [f"{y}Q{i}" for y in range(2012, 2027) for i in range(1, 5) if f"{y}Q{i}" not in t])
