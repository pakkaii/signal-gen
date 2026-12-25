"""Quarter averages of the European Central Bank's daily rates, US$ per Swiss franc (file saved by studies/c_cosco, 23 December 2026)."""
import csv, io, pathlib, zipfile
H = pathlib.Path(__file__).resolve().parent; z = zipfile.ZipFile(H.parent / 'c_cosco/data/eurofxref-hist-2026-12-23.zip'); S = {}
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), 'utf-8')):
    if r['Date'] >= '2015' and r['USD'] != 'N/A' and r['CHF'] != 'N/A': S.setdefault(f"{r['Date'][:4]}Q{(int(r['Date'][5:7]) + 2) // 3}", []).append(float(r['USD']) / float(r['CHF']))
with open(H / 'data/ecb.csv', 'w', newline='') as h: w = csv.writer(h); w.writerow(['quarter', 'usd_per_chf', 'days']); w.writerows([q, round(sum(v) / len(v), 6), len(v)] for q, v in sorted(S.items()))
