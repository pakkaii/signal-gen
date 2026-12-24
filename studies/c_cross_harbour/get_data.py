"""Downloads from HKEXnews (owner-reported permission of 21 Dec 2026), one at a time, 10 s apart, stop at any refusal.
Results announcements 2012 on, then profit notices and the 2018, 2015 and 2020 notices. The documents are never committed. Needs data/list.json."""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
D = net.DATA; index = []
for x in json.loads(json.load(open(D / 'list.json', encoding='utf-8'))['result']):
    t = re.sub(r'\s+', ' ', html.unescape(x['TITLE'])).strip(); d = x['DATE_TIME']; y = int(d[6:10]); link = x['FILE_LINK']
    if y < 2012 or not link.lower().endswith('.pdf'): continue
    if re.search(r'results announcement', t, re.I): kind = 'results'
    elif re.search(r'profit (alert|warning)', t, re.I): kind = 'alerts'
    elif re.search(r'^voluntary announcement|^announcement$|connected transaction|rule 13\.70|voluntary conditional general cash offer by|^composite document', t, re.I) and 'DELAY' not in t: kind = 'other'
    else: continue
    index.append(dict(kind=kind, date=f'{y}-{d[3:5]}-{d[:2]}', time=d[11:], title=t, file=f"{kind}/{y}{d[3:5]}{d[:2]}_{link.rsplit('/', 1)[1]}", link=link))
index.sort(key=lambda i: ['results', 'alerts', 'other'].index(i['kind'])); json.dump(index, open(D / 'index.json', 'w', encoding='utf-8'), indent=1)
import collections; print(collections.Counter(i['kind'] for i in index), flush=True)
for i in index:
    s, h, b = net.fetch('https://www1.hkexnews.hk' + i['link'], D / i['file'])
    if s != 200: print(s, i['file'], flush=True)
    if s in (401, 403, 418, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
