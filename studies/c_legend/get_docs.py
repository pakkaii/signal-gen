"""Downloads Legend's papers from HKEXnews (owner-reported permission of 21 Dec 2026) through net.py, 15 seconds apart. Stops at any refusal.
  get_docs.py other     profit alerts, disposal and purchase notices, one of Legend's own notices of Lenovo's results (none holds Legend's revenue): before the rules are fixed
  get_docs.py results   prospectus and results announcements: only after the rules and the scorer are committed
Writes documents.csv (kind, date, time, title, link, file) for everything in the title list."""
import csv, html, json, re, sys
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; I = []
for x in json.loads(json.load(open(D / 'list_legend.json', encoding='utf-8'))['result']):
    t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'; link = x['FILE_LINK']
    if re.search(r'announcement of (interim|annual) results for the', t, re.I): kind = 'results'
    elif t == 'GLOBAL OFFERING' and link.endswith('ltn20150616019.pdf'): kind = 'results'
    elif re.search(r'profit (alert|warning)', t, re.I): kind = 'alerts'
    elif re.search(r'subsidiary of the .*(first quarter results|for the f|third quarter results|for the t)|lenovo group limited, a subsidiary', t, re.I): kind = 'lenovo_notice'
    elif re.search(r'disposal of equity interests and debts|disposal of equity interest in two|deemed disposal of equity interests in a sub|closing of major transaction|disposal of 11|nine months ended september 30, 2015', t, re.I): kind = 'deals'
    else: continue
    I.append([kind, iso, d[11:], t, link, f"{kind}/{iso.replace('-', '')}_{link.rsplit('/', 1)[1]}"])
I.sort()
with open('documents.csv', 'w', newline='', encoding='utf-8') as h: w = csv.writer(h); w.writerow(['kind', 'date', 'time_hk', 'title', 'link', 'file']); w.writerows(I)
mode = sys.argv[1] if len(sys.argv) > 1 else 'list'
want = {'other': ('alerts', 'deals'), 'results': ('results',)}.get(mode, ())
print({k: sum(i[0] == k for i in I) for k in sorted({i[0] for i in I})}, flush=True)
for i in I:
    if i[0] not in want and not (mode == 'other' and i[5].endswith('20260813_2026081300165.pdf')): continue
    s, h, b = net.fetch('https://www1.hkexnews.hk' + i[4], D / i[5])
    if s != 200: print(s, i[5], flush=True)
    if s in (401, 403, 418, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
