"""Monthly average exchange rates from the European Central Bank's daily file already in the project
(downloaded for studies/c_stock_clock, last day 23 December 2026) -> fx.csv. No new request is sent."""
import csv, io, sys, zipfile, collections, statistics as st
SRC = "../c_stock_clock/data/eurofxref-hist-2026-12-23.zip"
z = zipfile.ZipFile(SRC); t = z.read(z.namelist()[0]).decode()
m = collections.defaultdict(lambda: collections.defaultdict(list)); last = ""
for r in csv.DictReader(io.StringIO(t)):
    d = r["Date"]
    if d < "2010": continue
    last = max(last, d); u, s, n = (float(r[k]) for k in ("USD", "SEK", "NOK"))
    for k, v in (("sek_per_usd", s / u), ("nok_per_usd", n / u), ("sek_per_nok", s / n)): m[d[:7]][k].append(v)
with open("fx.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["month", "sek_per_usd", "nok_per_usd", "sek_per_nok", "days"])
    for k in sorted(m): w.writerow([k] + [round(st.mean(m[k][c]), 5) for c in ("sek_per_usd", "nok_per_usd", "sek_per_nok")] + [len(m[k]["sek_per_usd"])])
print(len(m), "months, last day", last)
