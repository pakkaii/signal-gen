"""Downloads from HKEXnews (owner-reported permission of 21 Dec 2026), one request at a time, 10 s apart, stop at any refusal.
Needs data/list_<co>.json (HKEXnews title search, ids 2406, 2696, 6871). Order: quarter-end monthly notices, results documents, profit alerts, first months of a quarter (BYD and Great Wall 2013, 2018 only)."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; jobs = [[], [], []]; index = []; START = dict(southern=2014, byd=2016, gwm=2012)
for c in START:
    for x in json.loads(json.load(open(D / f'list_{c}.json', encoding='utf-8'))['result']):
        t = re.sub(r'\s+', ' ', x['TITLE']).strip(); d = x['DATE_TIME']; y, mo = int(d[6:10]), int(d[3:5]); link = x['FILE_LINK']
        if y < START[c] or not link.lower().endswith('.pdf'): continue
        if re.search(r'key operating data|sales volume (for|of)', t, re.I): kind = 'monthly'; k = 0 if (mo - 2) % 12 + 1 in (3, 6, 9, 12) else None
        elif re.search(r'(first|third) quarterly report|interim results|annual results|results announcement for the year|preliminary (financial|results)|unaudited (annual )?results', t, re.I) and not re.search(r'briefing|convening|date of|board|proposed|delay|corrections|meeting|proposal|estimated', t, re.I): kind = 'results'; k = 1
        elif re.search(r'estimated|profit alert|profit warning|profit forecast|decrease in results|increase in results', t, re.I): kind = 'alerts'; k = 2
        else: continue
        if k is None: continue
        f = f"{c}/{kind}/{y}{d[3:5]}{d[:2]}_{link.rsplit('/', 1)[1]}"; jobs[k].append((link, f)); index.append(dict(company=c, kind=kind, date=f'{y}-{d[3:5]}-{d[:2]}', time=d[11:], title=t, file=f, link=link))
json.dump(index, open(D / 'index.json', 'w', encoding='utf-8'), indent=1); print([len(j) for j in jobs], flush=True)
if '--list' in sys.argv: sys.exit()
for j in jobs:
    for link, f in j:
        s, h, b = net.fetch('https://www1.hkexnews.hk' + link, D / f)
        if s != 200: print(s, f, flush=True)
        if s in (401, 403, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
