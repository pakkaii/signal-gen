"""Downloads from HKEXnews (owner-reported permission of 21 Dec 2026), one request at a time, 10 s apart, stop at any refusal.
Needs data/list_shenhua.json and data/list_chinacoal.json (HKEXnews title search, ids 9124 and 13272).
Order: monthly data for quarter-end months, results documents, monthly data for April, July and October."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
sys.stdout.reconfigure(encoding='utf-8')
D = net.DATA; MON = 'JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER'.split()
jobs = [[], [], []]; index = []
for c in ('shenhua', 'chinacoal'):
    for x in json.loads(json.load(open(D / f'list_{c}.json', encoding='utf-8'))['result']):
        t = re.sub(r'\s+', ' ', x['TITLE']).strip(); d = x['DATE_TIME']; y = int(d[6:10]); mo = int(d[3:5]); link = x['FILE_LINK']
        if y < 2009 or not link.lower().endswith('.pdf'): continue
        if re.search(r'operational data|operating data', t, re.I):
            mm = (mo - 2) % 12 + 1; kind = 'monthly'; k = 0 if mm in (3, 6, 9, 12) else 2 if mm in (4, 7, 10) else None      # published the month after
        elif re.search(r'(first|third) quarterly report|quarterly report|interim results|annual results|preliminary financial', t, re.I) and not re.search(r'briefing|convening|participat|date of|board', t, re.I): kind = 'results'; k = 1
        else: continue
        if k is None: continue
        f = f"{c}/{kind}/{y}{d[3:5]}{d[:2]}_{link.rsplit('/', 1)[1]}"; jobs[k].append((link, f)); index.append(dict(company=c, kind=kind, date=f'{y}-{d[3:5]}-{d[:2]}', title=t, file=f, link=link))
json.dump(index, open(D / 'index.json', 'w', encoding='utf-8'), indent=1); print([len(j) for j in jobs], flush=True)
if '--list' in sys.argv: sys.exit()
for j in jobs:
    for link, f in j:
        s, h, b = net.fetch('https://www1.hkexnews.hk' + link, D / f)
        if s != 200: print(s, f, flush=True)
        if s in (401, 403, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
