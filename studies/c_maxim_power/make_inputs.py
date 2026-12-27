"""Turns the saved AESO files into data/hourly.csv (hour, pool price, HRM output) and the saved Alberta page into data/gas.csv.
Checks only: hours per day, price in the meter file against the price report, and output against the plant's printed output. No money sum is made here."""
import calendar, csv, datetime as dt, glob, gzip, html, io, re
price, volp, mwh = {}, {}, {}
for f in sorted(glob.glob("data/aeso/price_*.csv.gz")):
    for r in csv.reader(io.StringIO(gzip.open(f, "rt", encoding="utf-8").read())):
        m = re.match(r"(\d\d)/(\d\d)/(\d{4}) (\d\d\*?)$", r[0]) if r else None
        if m and r[1] not in ("", "-"): price[(f"{m[3]}-{m[1]}-{m[2]}", m[4])] = float(r[1])
def read_vol(text):
    day, hours = None, None
    for r in csv.reader(io.StringIO(text)):
        if len(r) == 1:
            try: day = dt.datetime.strptime(r[0].strip().rstrip("."), "%B %d, %Y").date().isoformat()
            except ValueError: pass
        elif len(r) > 20 and r[:3] == ["-", "-", "-"]:
            if r[3].startswith("Hour"): hours = [x.replace("Hour", "").strip() for x in r[3:]]
            else: volp.update({(day, k): v for k, v in zip(hours, r[3:])})
        elif len(r) > 20 and r[2] == "HRM": yield day, hours, r[3:]
P = glob.glob("data/aeso/vol_*.csv.gz")
for f in sorted(P):
    for day, hours, v in read_vol(gzip.open(f, "rt", encoding="utf-8").read()):
        for k, x in zip(hours, v):
            if x.strip() not in ("", "-"): mwh[(day, k)] = float(x)
key = lambda d, k: (d, f"{int(k.rstrip("*")):02d}" + ("*" if k.endswith("*") else ""))
M = {key(*k): v for k, v in mwh.items()}; V = {key(*k): v for k, v in volp.items()}
odd = sorted({k[1] for k in M} - {k[1] for k in price}); print("hour labels in the meter file not in the price report:", odd)
diff = [(k, V[k], price.get(k)) for k in V if k in price and abs(float(V[k] or 0) - price[k]) > .011]
print("price compared in", sum(k in price for k in V), "hours, different in", len(diff), diff[:3])
print("meter hours without a price:", [k for k in M if k not in price][:5])
with open("data/hourly.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date", "hour", "price", "mwh"])
    for (d, h), p in sorted(price.items()): w.writerow([d, h, p, M.get((d, h), "")])
s = open("data/site/alberta_gasref_2026-12-25.html", encoding="utf8").read()
t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))); t = t[t.index("Table 1."):t.index("Table 2.")]
with open("data/gas.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["year", "month", "cad_per_gj"])
    for y in range(2017, 2027):
        x = re.search(rf"\b{y} ((?:-?\d+\.\d\d ?)+)", t)[1].split(); assert len(x) == (12 if y < 2026 else 10), (y, len(x))
        for m, g in enumerate(x, 1): w.writerow([y, m, g])
q = lambda d: f"{d[:4]}Q{(int(d[5:7]) + 2) // 3}"
C = {r["quarter"]: r for r in csv.DictReader(open("company.csv", encoding="utf-8"))}
print("\nquarter  hours  priced  metered  meter MWh   printed MWh  gap%   average price  printed")
for k in sorted({q(d) for d, _ in M}):
    hrs = [x for x in price if q(x[0]) == k]; g = sum(v for (d, _), v in M.items() if q(d) == k)
    y, n = int(k[:4]), int(k[5]); need = sum(calendar.monthrange(y, m)[1] for m in range(3 * n - 2, 3 * n + 1)) * 24 + {1: -1, 4: 1}.get(n, 0)
    c = C.get(k); print(k, need, len(hrs), sum(1 for d, _ in M if q(d) == k), f"{g:11.0f}", *( [f"{float(c['mwh']):9.0f} {(g / float(c['mwh']) - 1) * 100:+.3f}"] if c else []), f"{sum(price[x] for x in hrs) / len(hrs):8.2f}", c["market_printed"] if c else "")
print("last metered day:", max(d for d, _ in M))
