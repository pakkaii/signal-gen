"""First-printed revenue by region from each results announcement -> revenue.csv. Second half = year less first half. Every number is looked up in its document's text."""
import csv, pathlib, re
H = pathlib.Path(__file__).resolve().parent; D = [r for r in csv.DictReader(open(H / 'documents.csv', encoding='utf-8')) if r['kind'] == 'results']
# results date: mainland, other, group (mainland = jewellery + watches while they were printed apart; other = everything else)
V = {'2012-06-26': ([32016.4], 24554.7, 56571.1), '2012-11-29': ([14038.1], 11397.9, 25436.0), '2013-06-18': ([30308.4], 27125.5, 57433.9), '2013-11-26': ([19415.9], 18352.2, 37768.1),
 '2014-06-17': ([40516.3, 1631.9], 35258.9, 77407.1), '2014-11-25': ([15988.7, 1022.6], 12308.2, 29319.5), '2015-06-05': ([35911.2, 1931.0], 26434.8, 64277.0), '2015-11-24': ([15764.4, 895.0], 11464.2, 28123.6),
 '2016-06-07': ([31855.6, 1814.8], [22165.7, 755.4], 56591.5), '2016-11-22': ([12001.1, 849.6], [8351.9, 323.5], 21526.1), '2017-06-08': ([31019.1], 20226.4, 51245.5), '2017-11-21': ([14944.0], 9810.3, 24754.3),
 '2018-06-07': ([36804.5], 22351.9, 59156.4), '2018-11-29': ([18021.7], 11681.2, 29702.9), '2019-06-06': ([42432.0], 24228.9, 66660.9), '2019-11-28': ([20224.1], 9309.1, 29533.2), '2020-06-11': ([40762.8], 15988.0, 56750.8),
 '2020-11-24': ([21216.0], 3457.4, 24673.4), '2021-06-08': ([59698.2], 10465.6, 70163.8), '2021-11-23': ([38549.9], 5636.1, 44186.0), '2022-06-09': ([86931.7], 12006.0, 98937.7), '2022-11-24': ([40927.4], 5608.0, 46535.4),
 '2023-06-08': ([81623.0], 13061.4, 94684.4), '2023-11-23': ([40680.2], 8846.1, 49526.3), '2024-06-13': ([89698.0], 19015.0, 108713.0), '2024-11-26': ([33031.2], 6376.5, 39407.7), '2025-06-12': ([74555.5], 15100.5, 89656.0),
 '2025-11-25': ([32194.3], 6791.8, 38986.1), '2026-06-11': ([75973.5], 18424.9, 94398.4), '2026-11-24': ([34917.0], 9346.1, 44263.1)}
def page(txt, *nums):                                     # page that holds all the numbers on one line
    p = 0
    for l in txt.split('\n'):
        if l.startswith('#### page'): p = int(l.split()[-1])
        if all(f'{n:,.1f}' in l for n in nums): return p
    return None
P, rows = {}, []
for r in D:
    ml, ot, t = V[r['date']]; ot = ot if isinstance(ot, list) else [ot]; txt = (H / 'data/txt' / ('results_' + r['file'][8:-4] + '.txt')).read_text(encoding='utf-8'); p = page(txt, *ml, *ot, t)
    assert p and abs(sum(ml) + sum(ot) - t) < .11, r['date']; assert re.search(r'Revenue[^\n]*' + re.escape(f'{t:,.1f}'), txt), r['date']
    P[r['date']] = (round(sum(ml), 1), round(sum(ot), 1), t, r, p)
o, first = next((x for x in D if x['date'] == '2012-11-29')), None; txt = (H / 'data/txt' / ('results_' + o['file'][8:-4] + '.txt')).read_text(encoding='utf-8'); assert page(txt, 13371.4, 10503.1, 23874.5)
L = lambda r: 'https://www1.hkexnews.hk' + r['link']
rows.append(['2011-09', 23874.5, 13371.4, 10503.1, '2012-11-29', L(o), page(txt, 13371.4, 10503.1, 23874.5), 'comparative printed a year later: no first print in English'])
half = (13371.4, 10503.1, 23874.5)
for d in sorted(P):
    m, k, t, r, p = P[d]; y = int(d[:4])
    if d[5:7] == '06': rows.append([f'{y}-03', round(t - half[2], 1), round(m - half[0], 1), round(k - half[1], 1), d if d != '2012-06-26' else '2012-11-29', L(r), p, 'full year less first half'])
    else: half = (m, k, t); rows.append([f'{y}-09', t, m, k, d, L(r), p, ''])
with open(H / 'revenue.csv', 'w', newline='', encoding='utf-8') as h: w = csv.writer(h); w.writerow(['half', 'value', 'mainland', 'other', 'release_date', 'link', 'page', 'note']); w.writerows(rows)
# the company's own second-half columns (HK$ million, whole numbers) as a check on the subtraction
for d, h in (('2018-06-07', '2018-03'), ('2019-06-06', '2019-03'), ('2020-06-11', '2020-03'), ('2021-06-08', '2021-03'), ('2022-06-09', '2022-03'), ('2023-06-08', '2023-03'), ('2024-06-13', '2024-03'), ('2025-06-12', '2025-03'), ('2026-06-11', '2026-03')):
    x = next(r for r in rows if r[0] == h); t = (H / 'data/txt' / ('results_' + P[d][3]['file'][8:-4] + '.txt')).read_text(encoding='utf-8'); print(h, [any(f'{int(v) + e:,}' in t for e in (0, 1)) for v in x[1:4]])
for r in rows: print(r[:5])
