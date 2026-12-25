"""Downloads Chow Tai Fook's operating updates, alerts, results announcements and results slides from HKEXnews (owner-reported permission of 21 Dec 2026)
through net.py. Stops at any refusal. Writes documents.csv (kind, date, time, title, link, local file)."""
import csv, html, json, re, sys
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; J = {}
KINDS = [('results', r'(annual|interim) results( announcement)? for the'), ('slides', r'^presentation on'), ('updates', r'key operational data'),
         ('alerts', r'profit alert|profit warning|gold hedging|formation of joint venture|8,800,000,000.*DUE 2030$|national association of financial market|supplemental announcement to annual')]
for x in json.loads(json.load(open(D / 'list_ctf.json', encoding='utf-8'))['result']):
    t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'; link = x['FILE_LINK']
    if not link.lower().endswith('.pdf') or re.search(r'adjustment of conversion|notice of|dividend for|form of proxy|date of board', t, re.I): continue
    k = next((k for k, rx in KINDS if re.search(rx, t, re.I)), None)
    if k: r = [k, iso, d[11:], t, link, f"{k}/{iso.replace('-', '')}_{link.rsplit('/', 1)[1]}"]; J[link] = min(J.get(link, r), r)      # the same file listed twice: keep the earlier time
R = sorted(J.values(), key=lambda r: (r[0], r[1], r[2]))
with open('documents.csv', 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h); w.writerow(['kind', 'date', 'time_hk', 'title', 'link', 'file']); w.writerows(R)
print({k: sum(r[0] == k for r in R) for k, _ in KINDS}, flush=True)
if '--list' in sys.argv: print(*[r[1:4] for r in R if r[0] in ('results', 'slides', 'alerts')], sep='\n'); sys.exit()
for k in ('updates', 'alerts', 'results', 'slides'):
    for r in [r for r in R if r[0] == k]:
        s, h, b = net.fetch('https://www1.hkexnews.hk' + r[4], D / r[5])
        if s != 200: print(s, r[5], flush=True)
        if s in (401, 403, 418, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
