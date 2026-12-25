"""Downloads the parent's and OOIL's papers from HKEXnews (owner-reported permission of 21 Dec 2026) through net.py. Stops at any refusal.
Writes documents.csv (title, date, time, link). Order: OOIL's quarterly updates, the parent's quarterly reports, results announcements, then profit alerts."""
import csv, html, json, re, sys
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; I = []
for who in ('ooil', 'parent'):
    for x in json.loads(json.load(open(D / f'list_{who}.json', encoding='utf-8'))['result']):
        t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'; link = x['FILE_LINK']
        if not link.lower().endswith('.pdf') or iso < '2013-08-01': continue
        if who == 'ooil':
            if not re.search('unaudited quarterly operational update', t, re.I): continue
            kind = 'ooil'; k = 0
        elif re.search('(first|third) quarterly report', t, re.I): kind = 'quarterly'; k = 1
        elif re.search('(annual results for the year|announcement of 20.. interim results)', t, re.I): kind = 'results'; k = 2
        elif re.search(r'profit alert|profit warning|estimated (interim )?results|expected year-on-year|preliminary results|^estimate', t, re.I): kind = 'alerts'; k = 3
        else: continue
        I.append((k, kind, iso, d[11:], t, link, f"{kind}/{iso.replace('-', '')}_{link.rsplit('/', 1)[1]}"))
I = sorted(set(I))
with open('documents.csv', 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h); w.writerow(['kind', 'date', 'time_hk', 'title', 'link', 'file']); w.writerows([i[1:] for i in I])
print(len(I), flush=True)
if '--list' in sys.argv: sys.exit()
for i in I:
    s, h, b = net.fetch('https://www1.hkexnews.hk' + i[5], D / i[6])
    if s != 200: print(s, i[6], flush=True)
    if s in (401, 403, 418, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
