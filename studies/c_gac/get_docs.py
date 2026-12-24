"""Downloads GAC's notices and results from HKEXnews (owner-reported permission of 21 Dec 2026) through net.py. Stops at any refusal.
Order: quarter-end monthly notices, quarterly reports, half-year and yearly results, alerts and other papers. Writes documents.csv (title, date, time, link)."""
import csv, html, json, re, sys
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; J = [[], [], [], []]; I = []
for x in json.loads(json.load(open(D / 'list_gac.json', encoding='utf-8'))['result']):
    t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'; mo = int(d[3:5]); link = x['FILE_LINK']
    if not link.lower().endswith('.pdf'): continue
    if re.search('report on production and sales', t, re.I): kind = 'monthly'; k = 0 if (mo - 2) % 12 + 1 in (3, 6, 9, 12) or 'upplemental' in t else None
    elif re.search('(first|third) quarterly report', t, re.I): kind = 'quarterly'; k = 1
    elif re.search('(interim|annual) results announcement', t, re.I): kind = 'results'; k = 2
    elif re.search(r'profit alert|profit warning|estimated (annual|results|reduction)|estimated reduction|price sensitive information$|business update|incentive scheme|material asset reorg|potential major and|proposed grant', t, re.I) and not re.search('notice of|form of proxy|reply', t, re.I): kind = 'alerts'; k = 3
    else: continue
    f = f"{kind}/{iso.replace('-', '')}_{link.rsplit('/', 1)[1]}"; I.append((kind, iso, d[11:], t, link, f, k is not None))
    if k is not None: J[k].append((link, f))
with open('documents.csv', 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h); w.writerow(['kind', 'date', 'time_hk', 'title', 'link', 'file', 'downloaded']); w.writerows(sorted(set(I), key=lambda r: (r[0], r[1], r[2])))
print([len(j) for j in J], flush=True)
if '--list' in sys.argv: sys.exit()
for j in J:
    for link, f in j[::-1]:
        s, h, b = net.fetch('https://www1.hkexnews.hk' + link, D / f)
        if s != 200: print(s, f, flush=True)
        if s in (401, 403, 418, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
