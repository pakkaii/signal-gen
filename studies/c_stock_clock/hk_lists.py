"""Lists of announcements of the Hong Kong candidates (HKEXnews, permission reported by the owner on 21 Dec 2026). Titles and dates only."""
import json, re, html, sys, csv
from net import fetch, DATA
sys.stdout.reconfigure(encoding='utf-8')
ID = dict(texhong=8327, weiqiao=6556, leoch=55030, jiangnan=73715, fountain=831, tsl=827); GONE = ('weiqiao', 'jiangnan')
R = []
for n, i in ID.items():
    s, h, b = fetch(f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category={int(n in GONE)}&market=SEHK&documentType=-1&fromDate=19990401&toDate=20261226&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E&stockId={i}', DATA / f'hk/list_{n}.json')
    if s != 200: print(n, s); continue
    r = json.loads(json.loads(b)['result']); k = 0
    for x in r:
        t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'
        if x['FILE_LINK'].lower().endswith('.pdf') and re.search(r'results|report', t, re.I) and re.search(r'annual|interim|final|half|quarter|month|year', t, re.I) and not re.search(r'notice|poll|date of|proxy|closure|meeting|environment|ESG|supplement|clarif', t, re.I):
            R.append([n, iso, t, x['FILE_LINK']]); k += 1
    print(n, len(r), 'titles', k, 'kept')
csv.writer(open(DATA / 'hk/titles.csv', 'w', newline='', encoding='utf-8')).writerows(sorted(R))
for r in sorted(R):
    if r[1] >= '2011': print(r[0], r[1], r[2][:95])
