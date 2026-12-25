"""Reads Weichai's saved papers (data/txt, from to_text.py) and writes segment.csv (figure A) and group.csv (figure B), RMB million, first prints with date, link and page."""
import csv, pathlib, re
H = pathlib.Path(__file__).resolve().parent; T = H / 'data' / 'txt'; docs = list(csv.DictReader(open(H / 'documents.csv', encoding='utf-8')))
num = lambda s: [float(x.replace(',', '')) / 1e6 for x in re.findall(r'\d{1,3}(?:,\d{3})+\.\d\d', s)]
def lines(d):
    p = 0
    for l in open(T / (d['file'].replace('/', '_')[:-4] + '.txt'), encoding='utf-8'):
        if l.startswith('#### page'): p = int(l.split()[-1])
        else: yield p, l
U = lambda d: 'https://www1.hkexnews.hk' + d['link']; S, G, seen = [], [], set()
for d in docs:
    if d['kind'] == 'alerts': continue
    t = d['title']; y = int(re.findall(r'20\d\d', t)[-1])
    if d['kind'] == 'results':
        per = f'{y}H1' if 'INTERIM' in t else f'FY{y}'
        if per in seen: continue                                                           # the interim paper of August 2014 was posted twice, with the same figures
        seen.add(per); hit = [(p, num(l)) for p, l in lines(d) if l.startswith('Sale to external customers')]; p, v = hit[0]
        assert abs(sum(v[:-1]) - v[-1]) < .01, (per, v)                                    # the segments add up to the group
        if y > 2014 or per == 'FY2014': S.append([per, round(v[-2], 2), 'RMB million', d['date'], d['time_hk'], U(d), p])   # logistics is the last segment before the total
        G.append([per, round(v[-1], 2), round(hit[1][1][-1], 2) if len(hit) > 1 else '', 'RMB million', d['date'], U(d), p])
    elif d['kind'] == 'quarterly':
        per = f"{y}Q{1 if 'FIRST' in t else 3}"
        if per in seen: continue
        for p, l in lines(d):                                                              # the consolidated income statement: this period, the same period a year ago
            if re.match(r'(1\.|I\.)?\W*(\(cid:\d+\))?Total\W*(\(cid:\d+\))?(operating )?revenue', l, re.I) and len(num(l)) == 2:
                seen.add(per); v = num(l); G.append([per, round(v[0], 2), round(v[1], 2), 'RMB million', d['date'], U(d), p]); break
        else: print('not read:', per, d['file'])
B = {r[0]: r for r in G}                                                                    # from 2021 the third quarterly report prints a nine-month statement only: less the six months of August, both columns
for r in G:
    h = r[0][:4] + 'H1'
    if r[0].endswith('Q3') and r[1] > B[h][1]: r[1], r[2] = round(r[1] - B[h][1], 2), round(r[2] - B[h][2], 2)
for f, h, r in (('segment.csv', ['period', 'value', 'unit', 'release', 'time_hk', 'link', 'page'], S), ('group.csv', ['period', 'value', 'prior', 'unit', 'release', 'link', 'page'], G)):
    with open(H / f, 'w', newline='', encoding='utf-8') as o: w = csv.writer(o); w.writerow(h); w.writerows(r)
    print(f, len(r))
