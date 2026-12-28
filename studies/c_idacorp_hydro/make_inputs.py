"""Builds data/reported.csv from the figures read by eye (data/readings.csv, local), checks them, and writes inputs_sha256.txt.
Prints counts and checks only."""
import csv, hashlib, pathlib
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
R = list(csv.DictReader(open(D / 'readings.csv', encoding='utf-8'))); V, rel, doc = {}, {}, {}
twice = [r for r in R if r['second_print']]
print('figures read', len(R), '; read again in a second report', len(twice), '; differing', [(r['quarter'], r['kind']) for r in twice if r['first_print'] != r['second_print']])
g = lambda q, k: next(int(r['first_print']) for r in R if r['quarter'] == q and r['kind'] == k)
for r in R:
    q = r['quarter']
    if r['kind'] == 'quarter': V[q], rel[q], doc[q] = g(q, 'quarter'), r['release'], f"{r['doc']} p.{r['page']}"
    if r['kind'] == 'year': V[q], rel[q], doc[q] = g(q, 'year') - g(q, 'nine months'), r['release'], f"{r['doc']} p.{r['page']} less nine months"
for y in range(2017, 2027):
    if y < 2026: d = g(f'{y}Q4', 'nine months') - sum(V[f'{y}Q{k}'] for k in (1, 2, 3)); print(y, 'printed nine months less sum of three quarters:', d)
with open(D / 'reported.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['quarter', 'value', 'release', 'source']); [w.writerow([q, V[q], rel[q], doc[q]]) for q in sorted(V)]
print('quarters', len(V), min(V), 'to', max(V))
with open(H / 'inputs_sha256.txt', 'w', encoding='utf-8', newline='\n') as f:
    fs = [D / 'readings.csv', D / 'reported.csv', D / 'outlook.csv'] + sorted((D / 'dart').glob('*.csv')) + sorted((D / 'nwrfc').glob('csv_*.csv'))
    for p in fs: f.write(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(H).as_posix()}\n")
print('files with a fingerprint', len(fs))
