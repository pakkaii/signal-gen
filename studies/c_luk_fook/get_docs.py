"""Downloads the results announcements, quarterly sales updates and profit alerts of Luk Fook (lf, 0590) and Chow Sang Sang (css, 0116) from HKEXnews
(permission reported by the owner on 21 Dec 2026, not seen by us) through net.py. Stops at any refusal. Writes documents.csv."""
import csv, html, json, re, sys
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; J = {}
KINDS = [('results', r'annual results|(annual|interim) results( annou[nc]+ement)? for|interim results annou'), ('alerts', r'profit alert|profit warning|convertible bond and business update'),
         ('updates', r'sales performance|same store sales|key operational data')]
for c in ('lf', 'css'):
    for x in json.loads(json.load(open(D / f'list_{c}.json', encoding='utf-8'))['result']):
        t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'; link = x['FILE_LINK']
        if not link.lower().endswith('.pdf') or iso < '2007-07' or re.search(r'notice of|dividend for|form of proxy|date of board|closure', t, re.I): continue
        k = next((k for k, rx in KINDS if re.search(rx, t, re.I)), None)
        if k: r = [c, k, iso, d[11:], t, link, f"{k}/{c}_{iso.replace('-', '')}_{link.rsplit('/', 1)[1]}"]; J[link] = min(J.get(link, r), r)
R = sorted(J.values(), key=lambda r: (r[0], r[1], r[2], r[3]))
with open('documents.csv', 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h); w.writerow(['company', 'kind', 'date', 'time_hk', 'title', 'link', 'file']); w.writerows(R)
print({(c, k): sum(r[0] == c and r[1] == k for r in R) for c in ('lf', 'css') for k, _ in KINDS}, flush=True)
if '--list' in sys.argv: sys.exit()
for k in ('results', 'alerts', 'updates'):
    for r in sorted([r for r in R if r[1] == k], key=lambda r: r[2], reverse=True):
        s, h, b = net.fetch('https://www1.hkexnews.hk' + r[5], D / r[6])
        if s != 200: print(s, r[6], flush=True)
        if s in (401, 403, 418, 429): sys.exit('refused: stop, not retried')
print('done', flush=True)
