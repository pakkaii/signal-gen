"""China Suntien notices and annual reports from HKEXnews (permission reported by the owner on 21 December 2026, not seen by us).
One request at a time, 10 s apart, stop at any refusal. Files stay in data/. Usage: get_notices.py [--list]"""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
D = net.DATA
MON = 'JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER'.split()
QTR = {'FIRST': 3, 'SECOND': 6, 'THIRD': 9, 'FOURTH': 12}
rows = json.loads(json.load(open(net.HERE.parent / 'idea_scout/data/round8_K/suntien_list.json', encoding='utf-8'))['result'])
idx = []
for x in rows:
    t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'
    m = re.search(r'OPERATING DATA OF ([A-Za-z]+) (\d{4})$', t, re.I); q = re.search(r'OPERATING DATA OF (\d{4}) (\w+) QUARTER', t, re.I)
    a = re.search(r'^(?:(20(?:16|23|24|25)) ANNUAL REPORT|ANNUAL REPORT (20(?:16|23|24|25)))$', t, re.I)
    if q: kind, per = 'quarter', f'{q[1]}-{QTR[q[2].upper()]:02d}'
    elif m: kind, per = 'month', f'{m[2]}-{MON.index(m[1].upper())+1:02d}'
    elif a: kind, per = 'annual', a[1] or a[2]
    else: continue
    idx.append(dict(kind=kind, period=per, date=iso, time=d[11:], title=t, file=f'{kind}/{per}.pdf', link='https://www1.hkexnews.hk' + x['FILE_LINK']))
order = {'annual': 0, 'quarter': 1, 'month': 1}
idx.sort(key=lambda i: i['period'], reverse=True); idx.sort(key=lambda i: order[i['kind']])
D.mkdir(exist_ok=True); json.dump(idx, open(D / 'index.json', 'w', encoding='utf-8'), indent=1)
print(len(idx), {k: sum(i['kind'] == k for i in idx) for k in order}, flush=True)
if '--list' in sys.argv: sys.exit()
for i in idx:
    s, h, b = net.fetch(i['link'], D / i['file'])
    if s != 200: print(s, i['file'], flush=True)
    if s in (401, 403, 429, 503): sys.exit('refused: stop, not retried')
print('done', flush=True)
