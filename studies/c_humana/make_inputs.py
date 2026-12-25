"""Writes revenue.csv, products.csv, annual_split.csv, guidance.csv, steps.csv from the pages read, and checks them against data.sec.gov company facts.
Product premiums, guidance and shares were typed from the pages cited; totals come from the first filing that carried them (facts.json) and must agree."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent; L = 'https://web.quartr.com/m/documents/'
F = json.load(open(H / 'data/sec/facts.json', encoding='utf-8'))['facts']['us-gaap']
def first(tag):
    o = {}
    for x in sorted(F[tag]['units']['USD'], key=lambda x: x['filed']): o.setdefault((x['start'], x['end']), x['val'] / 1e6)
    return o
prem, rev = first('PremiumsEarnedNet'), first('Revenues'); E = ['03-31', '06-30', '09-30', '12-31']; ST = ['01-01', '04-01', '07-01', '10-01']
def quarter(o, y, k):
    d = (f'{y}-{ST[k-1]}', f'{y}-{E[k-1]}')
    if d in o: return o[d], 'printed'
    return o[f'{y}-01-01', f'{y}-12-31'] - o[f'{y}-01-01', f'{y}-09-30'], 'year less nine months'
rel = {}   # results dates: first results filing (8-K item 2.02) after the quarter's end that is a results release
for r in csv.DictReader(open(H / 'filings.csv')):
    if r['form'] == '8-K' and '2.02' in r['items'].split(','): rel[r['filed']] = 1
DATES = '2014-02-05 2014-05-07 2014-07-30 2014-11-07 2015-02-04 2015-04-29 2015-07-29 2015-11-06 2016-02-10 2016-05-04 2016-08-03 2016-11-04 2017-02-08 2017-05-03 2017-08-02 2017-11-08 2018-02-07 2018-05-02 2018-08-01 2018-11-07 2019-02-06 2019-05-01 2019-07-31 2019-11-06 2020-02-05 2020-04-29 2020-08-05 2020-11-03 2021-02-03 2021-04-28 2021-07-28 2021-11-03 2022-02-02 2022-04-27 2022-07-27 2022-11-02 2023-02-01 2023-04-26 2023-08-02 2023-11-01 2024-01-25 2024-04-24 2024-07-31 2024-10-30 2025-02-11 2025-04-30 2025-07-30 2025-11-05 2026-02-11 2026-04-29 2026-07-29 2026-11-06'.split()
P = [f'{y}Q{k}' for y in range(2013, 2027) for k in range(1, 5) if (2013, 4) <= (y, k) <= (2026, 3)]; assert len(P) == len(DATES); D = dict(zip(P, DATES))
print('results dates not in the 8-K list:', [d for d in DATES if d >= '2014-11' and d not in rel])
# period: ind, grp, pdp, total premiums printed on that page, document, page, note
PROD = {'2017Q4': (7985, 1288, 915, 12824, 350368, 35, 'comparative printed a year later'), '2018Q1': (8970, 1524, 896, 13811, 350372, 25), '2018Q2': (8908, 1509, 914, 13713, 350371, 32), '2018Q3': (8912, 1542, 893, 13712, 350370, 34), '2018Q4': (8866, 1528, 881, 13705, 350368, 34),
 '2019Q1': (10709, 1632, 809, 15651, 350366, 25), '2019Q2': (10793, 1626, 818, 15776, 350365, 30), '2019Q3': (10752, 1609, 781, 15712, 350362, 31), '2019Q4': (10874, 1608, 757, 15809, 350361, 29),
 '2020Q1': (12794, 2011, 755, 18362, 350359, 24), '2020Q2': (13005, 1976, 731, 18556, 350357, 29), '2020Q3': (12949, 1880, 622, 18904, 114392, 34, 'read as comparative; release of the day on Quartr too'), '2020Q4': (12949, 1907, 634, 18364, 116916, 30, 'read as comparative'),
 '2021Q1': (14815, 1755, 664, 20124, 120974, 25, 'read as comparative'), '2021Q2': (14585, 1775, 662, 19978, 110621, 29), '2021Q3': (14642, 1737, 541, 19885, 114392, 33), '2021Q4': (14612, 1688, 504, 19835, 116916, 29),
 '2022Q1': (17052, 1875, 639, 22703, 120974, 24), '2022Q2': (16692, 1857, 606, 22266, 132319, 28), '2022Q3': (16007, 1792, 534, 21468, 127045, 27), '2022Q4': (15840, 1773, 490, 21275, 129127, 25),
 '2023Q1': (19809, 1765, 616, 25550, 155008, 24), '2023Q2': (19749, 1732, 568, 25495, 426966, 45), '2023Q3': (19637, 1695, 493, 25099, 426965, 46), '2023Q4': (19642, 1677, 512, 25128, 1839325, 22, 'read as comparative; the long release of the day is not on Quartr'),
 '2024Q1': (22448, 1989, 821, 28261, 426964, 39), '2024Q2': (22215, 1938, 867, 28142, 426967, 45), '2024Q3': (21856, 1913, 721, 27951, 1762246, 46), '2024Q4': (21500, 1891, 728, 27750, 1839325, 21),
 '2025Q1': (22681, 2322, 1448, 30514, 1913848, 38), '2025Q2': (22764, 2260, 1721, 30716, 3668557, 20, 'read as comparative; equals nine months less first and third quarters (2237328 p41)'), '2025Q3': (22456, 2240, 1755, 30711, 2237328, 41), '2025Q4': (22502, 2192, 1920, 30884, 2802523, 21),
 '2026Q1': (28252, 2911, 2617, 37709, 3270871, 37), '2026Q2': (28875, 2851, 2995, 38834, 3668557, 19), '2026Q3': (28619, 2793, 3014, 38701, 3688075, 48)}
def write(f, h, rows):
    with open(H / f, 'w', newline='', encoding='utf-8') as fh: w = csv.writer(fh); w.writerow(h); w.writerows(rows)
SEC = 'https://data.sec.gov/api/xbrl/companyfacts/CIK0000049071.json'; R = []; bad = 0
for p in P:
    y, k = int(p[:4]), int(p[5]); a, n = quarter(prem, y, k); t, m = quarter(rev, y, k)
    if p in PROD and PROD[p][3] != a: print('MISMATCH', p, a, PROD[p][3]); bad += 1
    c = PROD.get(p); R.append((p, round(a), round(t), D[p], L + str(c[4]) if c else SEC, c[5] if c else 'PremiumsEarnedNet, Revenues', f'premiums {n}; total revenue {m}'))
write('revenue.csv', 'period,value,total_revenue,release_date,link,page,note'.split(','), R)
write('products.csv', 'period,ind,grp,pdp,public,link,page,note'.split(','), [(p, *c[:3], '2019-02-06' if p == '2017Q4' else D[p], L + str(c[4]), c[5], c[6] if len(c) > 6 else '') for p, c in PROD.items()])
write('annual_split.csv', 'year,ind,grp,pdp,total,public,link,page'.split(','), [(2016, 31863, 4283, 4009, round(prem['2016-01-01', '2016-12-31']), '2017-02-17', L + '212627', 5), (2017, 32720, 5155, 3702, round(prem['2017-01-01', '2017-12-31']), '2018-02-16', L + '212626', 5)])
G = [('2018-05-02', 2018, 55.8, 56.4, 350372, 18, 'unchanged from 7 February 2018'), ('2018-08-01', 2018, 55.9, 56.5, 350371, 22), ('2018-11-07', 2018, 56.3, 56.7, 350370, 24), ('2019-02-06', 2019, 63.1, 63.7, 350368, 25), ('2019-05-01', 2019, 63.3, 63.9, 350366, 18), ('2019-07-31', 2019, 64.2, 64.8, 350365, 20), ('2019-11-06', 2019, 64.5, 64.8, 350362, 21),
 ('2020-02-05', 2020, 73.9, 74.5, 350361, 20), ('2020-04-29', 2020, '', '', 350359, 4, 'withdrawn'), ('2021-02-03', 2021, 80.3, 81.9, 5812636, 18, 'as "no change" in the April release'), ('2021-07-28', 2021, 82.5, 83.5, 110621, 20), ('2021-11-03', 2021, 83.1, 83.5, 114392, 24), ('2022-02-02', 2022, 91.6, 93.2, 116916, 21, 'no change in April, July and November'),
 ('2023-02-01', 2023, 102.7, 104.7, 155008, 18, 'as previous guidance in the April release'), ('2023-04-26', 2023, 104.4, 106.4, 155008, 18, 'later 2023 updates not on Quartr'), ('2024-01-25', 2024, 113, 113, 4107210, 5, 'approximately; no newer revenue figure in the short releases, remarks or 10-Qs of April, July and October 2024 on Quartr'),
 ('2025-02-11', 2025, 126, 128, 1839325, 14, 'same after the first quarter (2041862 p13)'), ('2025-07-30', 2025, 128, 128, 2041862, 13, 'at least; segment figure repeated 5 November 2025'), ('2026-02-11', 2026, 160, 160, 2802523, 14, 'at least; no change 29 July 2026 (3668557 p12)')]
write('guidance.csv', 'issued,year,low,high,link,page,note'.split(','), [(g[0], g[1], *[round(x * 1000) if x != '' else '' for x in g[2:4]], L + str(g[4]), g[5], g[6] if len(g) > 6 else '') for g in G])
C = 'https://www.cms.gov/newsroom/fact-sheets/ and yearly ratebook pages; addresses in requests_log.csv'
# year, change printed, coding trend to add, announced, bid, base premium, announced
S = [(2016, '', '', '', 64.66, 34.10, '2015-07-29'), (2017, .85, 2.2, '2016-04-04', 61.08, 35.63, '2016-07-29'), (2018, .45, 2.5, '2017-04-03', 57.93, 35.02, '2017-07-31'), (2019, 3.40, 3.1, '2018-04-02', 51.28, 33.19, '2018-07-31'), (2020, 2.53, 3.3, '2019-04-01', 47.59, 32.74, '2019-07-30'), (2021, 1.66, 3.56, '2020-04-06', 43.07, 33.06, '2020-07-29'),
 (2022, 4.08, 3.56, '2021-01-15', 38.18, 33.37, '2021-07-29'), (2023, 8.50, 0, '2022-04-04', 34.71, 32.74, '2022-07-29'), (2024, 3.32, 0, '2023-03-31', 64.28, 34.70, '2023-07-31'), (2025, 3.70, 0, '2024-04-01', 179.45, 36.78, '2024-07-29'), (2026, 5.06, 2.10, '2025-04-07', 239.27, 38.99, '2025-07-28')]
write('steps.csv', 'year,ma_change,coding_added,c_public,bid,base_premium,bid_public,source'.split(','), [(*s, C) for s in S])
print('mismatches', bad, 'quarters', len(R))
