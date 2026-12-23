"""Downloads from HKEXnews (owner-reported permission of 21 Dec 2026), one request at a time, 10 s apart, stop at any refusal.
Order: period-end monthly notices, results documents, alerts and updates. Needs data/list_<co>.json from get_lists.py."""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; jobs = [[], [], []]; index = []; START = dict(cathay=2011, geely=2009, airchina=2014, eastern=2014)
MON = dict(geely=r'sales volume', cathay=r'traffic figures', airchina=r'key operating data', eastern=r'operating data')
NOT = r'briefing|convening|date of|board (meeting|of directors)|proposed (delay|amend)|poll|voting|letter|form of proxy|notice of|overseas regulatory announcement announcement of unaudited|presentation'
for c in START:
    for x in json.loads(json.load(open(D / f'list_{c}.json', encoding='utf-8'))['result']):
        t = re.sub(r'\s+', ' ', html.unescape(x['TITLE'])).strip(); d = x['DATE_TIME']; y, mo = int(d[6:10]), int(d[3:5]); link = x['FILE_LINK']
        if y < START[c] or not link.lower().endswith('.pdf'): continue
        pm = (mo - 2) % 12 + 1
        if re.search(MON[c], t, re.I): kind = 'monthly'; k = 0 if pm in ((6, 12) if c == 'cathay' or (c == 'geely' and y < 2023) else (3, 6, 9, 12)) else None
        elif re.search(r'quarterly (report|results)|interim results|(annual|final) results', t, re.I) and not re.search(NOT, t, re.I): kind = 'results'; k = 1
        elif re.search(r'estimated|profit (alert|warning)|positive profit|update on|trading statement', t, re.I) and not re.search(r'possible major|progress update|connected', t, re.I): kind = 'alerts'; k = 2
        else: continue
        if k is None: continue
        f = f"{c}/{kind}/{y}{d[3:5]}{d[:2]}_{link.rsplit('/', 1)[1]}"; jobs[k].append((link, f)); index.append(dict(company=c, kind=kind, date=f'{y}-{d[3:5]}-{d[:2]}', time=d[11:], title=t, file=f, link=link))
json.dump(index, open(D / 'index.json', 'w', encoding='utf-8'), indent=1); print([len(j) for j in jobs], flush=True)
import collections; print(collections.Counter((i['company'], i['kind']) for i in index))
if '--list' in sys.argv: sys.exit()
for j in jobs:
    for link, f in j:
        s, h, b = net.fetch('https://www1.hkexnews.hk' + link, D / f)
        if s != 200: print(s, f, flush=True)
        if s in (401, 403, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
