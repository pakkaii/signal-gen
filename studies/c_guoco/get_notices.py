"""Guoco Group's own results notices and its re-publication of the results of Rank, GuocoLand and GL (GuocoLeisure), from HKEXnews
(permission reported by the owner on 21 December 2026, not seen by us). One request at a time, 10 s apart, stop at any refusal.
Files stay in data/. Usage: get_notices.py [--list]"""
import html, json, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
D = net.DATA; MON = dict(january=1, february=2, march=3, april=4, may=5, june=6, july=7, august=8, september=9, october=10, november=11, december=12)
rows = json.loads(json.load(open(D / 'list.json', encoding='utf-8'))['result']); idx = []
for x in rows:
    t = html.unescape(re.sub(r'\s+', ' ', x['TITLE'])).strip(); d = x['DATE_TIME']; iso = f'{d[6:10]}-{d[3:5]}-{d[:2]}'
    m = re.search(r'31 December (20\d\d)|30 June (20\d\d)', t, re.I)
    if not m or iso < '2010-01-01': continue
    per = f'{m[1]}-12' if m[1] else f'{m[2]}-06'
    if re.match(r'(Preliminary )?Announcement of (Interim|Final|Annual) Results', t, re.I): who = 'guoco'
    elif re.match(r'The Rank Group Plc - .*results', t, re.I): who = 'rank'
    elif re.match(r'GuocoLand Limited', t) and re.search('result|financial statement', t, re.I): who = 'guocoland'
    elif re.match(r'(GuocoLeisure|GL) Limited - ', t) and re.search('result|financial statement', t, re.I) and 'Guidance' not in t: who = 'gl'
    else: continue
    idx.append(dict(who=who, period=per, date=iso, time=d[11:], title=t, size=x['FILE_INFO'], file=f'{who}/{per}.pdf', link='https://www1.hkexnews.hk' + x['FILE_LINK']))
idx = [i for i in idx if i['who'] == 'guoco' or i['who'] == 'rank' or i['period'] >= '2010-12']
order = dict(guoco=0, guocoland=1, rank=2, gl=3); idx.sort(key=lambda i: (order[i['who']], i['period'])); json.dump(idx, open(D / 'index.json', 'w', encoding='utf-8'), indent=1)
for w in order: L = [i['period'] for i in idx if i['who'] == w]; print(w, len(L), 'double:', {p for p in L if L.count(p) > 1}, L[0], L[-1], flush=True)
if '--list' in sys.argv: sys.exit()
for i in idx:
    s, h, b = net.fetch(i['link'], D / i['file'])
    if s != 200: print(s, i['file'], flush=True)
    if s in (401, 403, 429, 503): sys.exit('refused: stop, not retried')
print('done', flush=True)
