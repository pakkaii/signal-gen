"""Downloads through net.py: (1) the company's operating-data files for June and December, January 2011 on, from cmport.com.hk (no robots file, no terms page);
(2) results announcements, reports, alerts and the parent's quarterly notices from HKEXnews (owner-reported permission of 21 Dec 2026). Stops at any refusal.
Writes documents.csv. Usage: get_docs.py site | hkex | list"""
import csv, html, json, re, sys
import net
sys.stdout.reconfigure(encoding='utf-8'); D = net.DATA; R = []
MON = dict(jan=1, feb=2, mar=3, apr=4, may=5, jun=6, june=6, jul=7, july=7, aug=8, sep=9, sept=9, oct=10, nov=11, dec=12)
page = (D / 'cmp_op_p6.html').read_text(encoding='utf-8')
for u, y, m in re.findall(r"<option value='(/UpFiles/[^']+\.pdf)'>\s*(20\d\d)\s*([A-Za-z]+)", page):
    m = MON[m.lower()]; up = re.search(r'/(20\d{12})\d*\.pdf', u)[1]
    R.append(['volumes', f'{up[:4]}-{up[4:6]}-{up[6:8]}', f'{up[8:10]}:{up[10:12]}', f'Operating data {y}-{m:02d}', 'https://www.cmport.com.hk' + u, f'volumes/{y}{m:02d}.pdf'])
KINDS = [('parent', r'(quarterly|interim|annual) report of the substantial shareholder'), ('results', r'(annual|interim) results( announcement)?$|unaudited annual results|audited annual results'),
         ('reports', r'^(annual|interim) report( 20\d\d)?$|^20\d\d (annual|interim) report$|supplemental announcement in relation to the 2018'), ('other', r'profit alert|three months ended 31 march 2018|completion of acquisition of tcp|concession agreement')]
for x in json.loads(json.load(open(D / 'list.json', encoding='utf-8'))['result']):
    t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'; l = x['FILE_LINK']
    k = next((k for k, rx in KINDS if re.search(rx, t, re.I)), None)
    if k and l.lower().endswith('.pdf') and not re.search('notification letter|poll', t, re.I): R.append([k, iso, d[11:], t, 'https://www1.hkexnews.hk' + l, f"{k}/{iso.replace('-', '')}_{l.rsplit('/', 1)[1]}"])
R.sort(key=lambda r: (r[0], r[1], r[2]))
with open('documents.csv', 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h); w.writerow(['kind', 'date', 'time', 'title', 'link', 'file']); w.writerows(R)
print({k: sum(r[0] == k for r in R) for k in ('volumes', 'parent', 'results', 'reports', 'other')}, flush=True)
mode = sys.argv[1]
todo = [r for r in R if (mode == 'site' and r[0] == 'volumes' and r[5][-6:-4] in ('06', '12')) or (mode == 'hkex' and r[0] in ('results', 'other')) or (mode == 'parent' and r[0] == 'parent' and re.search('quarterly', r[3], re.I)) or (mode == 'reports' and r[0] == 'reports' and r[1] > '2011' and re.search('annual', r[3], re.I))]
if mode == 'parent19': todo = [r for r in R if r[0] == 'parent' and r[1] in ('2019-03-29', '2020-04-15')]      # annual reports: quarterly sales of 2018 and 2019
if mode == 'early': todo = [r for r in R if r[0] == 'volumes' and r[5][-6:-4] in ('05', '11')]      # five-month files, for the early side version
if mode == 'parentfy': todo = [r for r in R if r[0] == 'parent' and re.search('annual report of', r[3], re.I)]      # full-year sales
if mode == 'list': print(*[r[:4] for r in R if r[0] != 'volumes'], sep='\n')
for r in todo:
    s, h, b = net.fetch(r[4], D / r[5])
    if s != 200: print(s, r[5], flush=True)
    if s in (401, 403, 418, 429): sys.exit('refused: stop, not retried')
print('done', len(todo), flush=True)
