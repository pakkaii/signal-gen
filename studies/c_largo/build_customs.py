"""Customs (Comex Stat, heading 2825, town of Maracas) and exchange rate (ECB) by quarter -> data/customs_q.csv"""
import json, csv, zipfile, io, collections
from statistics import mean
d = json.load(open('data/customs_2825.json', encoding='utf8'))['data']['list']
Q = collections.defaultdict(lambda: [0, 0, 0])
for r in d:
    if r['noMunMinsgUf'].startswith('Marac'):
        k = f"{r['year']}Q{(int(r['monthNumber']) + 2) // 3}"; Q[k][0] += float(r['metricFOB']); Q[k][1] += float(r['metricKG']); Q[k][2] += 1
z = zipfile.ZipFile('data/eurofxref-hist-2026-12-23.zip'); fx = collections.defaultdict(list)
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding='utf8')):
    if r['USD'] not in ('', 'N/A') and r['CAD'] not in ('', 'N/A'): fx[f"{r['Date'][:4]}Q{(int(r['Date'][5:7]) + 2) // 3}"].append(float(r['CAD']) / float(r['USD']))
w = csv.writer(open('data/customs_q.csv', 'w', newline='')); w.writerow(['q', 'fob', 'kg', 'months', 'fx'])
for q in sorted(Q): w.writerow([q, round(Q[q][0]), round(Q[q][1]), Q[q][2], round(mean(fx[q]), 5)])
print(len(Q), 'quarters; quarters without three months:', [q for q in Q if Q[q][2] != 3])
