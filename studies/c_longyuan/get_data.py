"""Downloads from HKEXnews (owner-reported permission of 21 Dec 2026), one request at a time, 10 s apart, stop at any refusal.
Needs data/list.json (get_list.py). Order: monthly notices of quarter-end months, results announcements, then the other monthly notices."""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
D = net.DATA
MON = 'JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER'.split()
jobs = [[], [], []]; index = []
for x in json.loads(json.load(open(D / 'list.json', encoding='utf-8'))['result']):
    t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'; link = x['FILE_LINK']
    m = re.search(r'power generation for ([a-z]+) (\d{4})', t, re.I)
    if m:
        mm = MON.index(m[1].upper()) + 1; per = f'{m[2]}-{mm:02d}'; kind = 'monthly'; k = 0 if mm % 3 == 0 else 2; f = f'monthly/{per}.pdf'
    elif re.search(r'results announcement for the|unaudited consolidated results for the', t, re.I):
        e = re.search(r'ended (\d+) (\w+) (\d{4})', t, re.I); mm = MON.index(e[2].upper()) + 1; per = f'{e[3]}-{mm:02d}'; kind = 'results'; k = 1; f = f'results/{per}.pdf'
    elif re.search(r'preannouncement for', t, re.I) and d[11:] != '12:20':
        per = iso; kind = 'pre'; k = 1; f = f'results/pre_{iso}.pdf'
    else: continue
    jobs[k].append((link, f)); index.append(dict(kind=kind, period=per, date=iso, time=d[11:], title=t, file=f, link='https://www1.hkexnews.hk' + link))
json.dump(sorted(index, key=lambda i: (i['kind'], i['period'])), open(D / 'index.json', 'w', encoding='utf-8'), indent=1); print([len(j) for j in jobs], flush=True)
if '--list' in sys.argv: sys.exit()
for j in jobs:
    for link, f in j:
        s, h, b = net.fetch('https://www1.hkexnews.hk' + link, D / f)
        if s != 200: print(s, f, flush=True)
        if s in (401, 403, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
