"""Downloads TravelSky's results announcements and its own operating-data and profit notices from HKEXnews (owner-reported permission of 21 Dec 2026), through net.py.
Stops at any refusal. Writes documents.csv (kind, date, time, title, link, local file). Titles come from data/list.json (HKEXnews title list, stock id 1625)."""
import csv, html, json, re, sys
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; R = []
for x in json.loads(json.load(open(D / 'list.json', encoding='utf-8'))['result']):
    t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'; link = x['FILE_LINK']
    if iso < '2009-03-01' or not link.lower().endswith('.pdf'): continue
    k = 'results' if re.search(r'announcement of (annual )?results', t, re.I) else 'notices' if re.search(r'operating (and financial )?data|profit (alert|warning)|novel coronavirus|clarification announcement regarding 2022', t, re.I) else None
    if k: R.append([k, iso, d[11:], t, link, f"{k}/{iso.replace('-', '')}_{link.rsplit('/', 1)[1]}"])
R.sort()
with open('documents.csv', 'w', newline='', encoding='utf-8') as h: w = csv.writer(h); w.writerow(['kind', 'date', 'time_hk', 'title', 'link', 'file']); w.writerows(R)
print({k: sum(r[0] == k for r in R) for k in ('results', 'notices')}, flush=True)
for r in R:
    s, h, b = net.fetch('https://www1.hkexnews.hk' + r[4], D / r[5])
    if s != 200: print(s, r[5], flush=True)
    if s in (401, 403, 418, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
