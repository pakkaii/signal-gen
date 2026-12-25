"""Downloads Weichai's papers from HKEXnews (owner-reported permission of 21 Dec 2026) through net.py. Stops at any refusal.
Writes documents.csv (kind, date, time, title, link). Results announcements first, then profit alerts and KION notices, then quarterly reports."""
import csv, html, json, re, sys
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; I = {}
for x in json.loads(json.load(open(D / 'list_en.json', encoding='utf-8'))['result']):
    t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'; link = x['FILE_LINK']
    if not link.lower().endswith('.pdf') or iso < '2014-03-01': continue
    if re.search(r'(interim|final) results announcement for the', t, re.I): kind, k = 'results', 0
    elif re.search(r'profit alert|profit warning|estimated results', t, re.I): kind, k = 'alerts', 1
    elif re.search(r'effective control over kion|to acquire dematic', t, re.I): kind, k = 'alerts', 1
    elif re.search(r'(first|third) quarterly report', t, re.I): kind, k = 'quarterly', 2
    else: continue
    I[link] = (k, kind, iso, d[11:], t, link, f"{kind}/{iso.replace('-', '')}_{link.rsplit('/', 1)[1]}")
I = sorted(I.values())
# a quarterly report comes as main text and full report: the full report is kept where there is one, main text only otherwise
full = {i[2] for i in I if i[1] == 'quarterly' and 'main text' not in i[4].lower()}
I = [i for i in I if not (i[1] == 'quarterly' and 'main text' in i[4].lower() and i[2] in full)]
with open('documents.csv', 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h); w.writerow(['kind', 'date', 'time_hk', 'title', 'link', 'file']); w.writerows([i[1:] for i in I])
print(len(I), flush=True)
if '--list' in sys.argv:
    for i in I: print(i[1:5], i[6])
    sys.exit()
for i in I:
    s, h, b = net.fetch('https://www1.hkexnews.hk' + i[5], D / i[6])
    if s != 200: print(s, i[6], flush=True)
    if s in (401, 403, 418, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
