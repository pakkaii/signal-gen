"""Writes revenue.csv, balance.csv, sales.csv (R$ million): first-printed figures with date, link and page. Most tables are pictures, so the figures were read by eye from the page and typed here. No forecast here."""
import csv, pathlib, re, unicodedata
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
D = {(r['quarter'], r['kind']): r for r in csv.DictReader(open(H / 'dates.csv', encoding='utf-8'))}
FIX = {('2019Q4', 'previa'): '2020-01-16', ('2026Q3', 'release'): '2026-11-11'}   # the 2019Q4 notice misprints its year (2019); 2026Q3 release read on Quartr
QL = 'https://web.quartr.com/m/documents/3690531'
date = lambda q, k: FIX.get((q, k)) or D[q, k]['date_inside']
link = lambda q, k: QL if (q, k) == ('2026Q3', 'release') else D[q, k]['url']
low = lambda s: unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
def pages(q, k, rx): f = H / f'data/txt/{q}_{k}.txt'; return [i for i, p in enumerate(re.split(r'##### page \d+', f.read_text(encoding='utf-8'))[1:], 1) if re.search(rx, low(p))] if f.exists() else []
qs = lambda a, b: [str(p) for p in pd.period_range(a, b, freq='Q')]
R = dict(zip(qs('2013Q1', '2026Q3'), [830, 1020, 1072, 950, 911, 1014, 1134, 1128, 1042, 1307, 1205, 1208, 990, 1097, 1096, 1067, 1014, 1129, 1245, 1372, 1229, 1317, 1352, 1521, 1509, 1559, 1569, 1420,
     1499, 1639, 1760, 1682, 1569.6, 1763.7, 1740.2, 1815.2, 1640.7, 1559.0, 1636, 1564, 1645, 1771, 1926, 1893, 1854, 2090, 2310, 2202, 2179, 2525, 2649, 2791, 2562, 2751, 3411]))
RP = {'2015Q1': 5, '2015Q2': 6, '2015Q3': 6, '2015Q4': 7, '2016Q1': 8, '2016Q2': 7, '2016Q3': 6, '2016Q4': 8, '2017Q1': 4, '2017Q2': 5, '2017Q3': 6, '2017Q4': 5, '2018Q1': 4, '2018Q2': 5, '2018Q3': 4, '2018Q4': 7, '2019Q1': 3, '2019Q2': 6, '2019Q3': 14, '2019Q4': 10,
      '2020Q1': 7, '2020Q2': 8, '2020Q3': 9, '2020Q4': 11, '2021Q1': 6, '2021Q2': 10, '2021Q3': 9, '2021Q4': 13, '2022Q1': 8, '2022Q2': 8, '2022Q3': 9, '2022Q4': 9, '2023Q1': 3, '2023Q2': 4, '2023Q3': 5, '2023Q4': 15,
      '2024Q1': 11, '2024Q2': 10, '2024Q3': 11, '2024Q4': 8, '2025Q1': 6, '2025Q2': 10, '2025Q3': 8, '2025Q4': 9, '2026Q1': 11, '2026Q2': 15, '2026Q3': 16}
how = lambda q: ('group total (Brazil only)' if q < '2020' else 'MRV without the US arm, Urba inside' if q < '2020Q4' else 'by subtraction: year (MRV 6,491.2 + Urba 89.0) less nine months 4,898' if q == '2020Q4' else
                 'by subtraction: half year 3,333.3 less first quarter 1,569.6' if q == '2021Q2' else 'MRV Incorporacao (homes; MRV + Sensia)')
pd.DataFrame([dict(quarter=q, public=date(q, 'release'), net=v, unit='R$ million', how=how(q), page=RP.get(q) or (pages(q, 'release', r'receita (operacional )?liquida.*\d') and [x for x in pages(q, 'release', r'receita (operacional )?liquida') if x >= 4] or [''])[0], link=link(q, 'release')) for q, v in R.items()]).to_csv(H / 'revenue.csv', index=False)
B = dict(zip(qs('2013Q4', '2026Q3'), [3172, 3651, 3724, 3810, 3698, 3603, 3243, 2862, 2656, 2460, 2310, 2186, 2059, 2038, 2099, 2177, 2416, 2396, 2408, 2255, 2196, 2019, 1852, 1693, 1629, 1847, 2077, 2340, 2512, 2576, 2541,
     2258, 1941, 1788, 1714, 1534, 1478, 1604, 1963, 2181, 2529, 2799, 3253, 3714, 4138, 4252, 4458, 4314, 4261, 4289, 4323, 4027]))
BP = {'2022Q3': 9, '2022Q4': 9, '2023Q1': 4, '2023Q2': 5, '2023Q3': 6, '2023Q4': 7, '2024Q1': 12, '2024Q2': 11, '2024Q3': 12, '2024Q4': 9, '2025Q1': 8, '2025Q2': 11, '2025Q3': 8, '2025Q4': 9, '2026Q1': 12, '2026Q2': 16, '2026Q3': 16}
def bp(q):
    if q in BP: return BP[q]
    return min([x for x in pages(q, 'release', r'resultado a apropriar') if x >= 10] or [''])   # the 'Resultado a apropriar' table
bh = lambda q: ('worked out: unbooked margin R$ 491 million / 32.0%' if q == '2022Q3' else 'worked out: unbooked margin R$ 501 million / 33.9%' if q == '2022Q4' else 'group table; Urba inside (about 10 to 35)' if '2020Q4' <= q <= '2021Q2' else 'homes line' if q > '2021Q2' else 'group table (Brazil only)')
pd.DataFrame([dict(quarter=q, public=date(q, 'release'), b=v, unit='R$ million', how=bh(q), page=bp(q), link=link(q, 'release')) for q, v in B.items()]).to_csv(H / 'balance.csv', index=False)
C = {'2014Q1': (1538, 1210.077, .213), '2014Q2': (1519, 1106.591, .271), '2014Q3': (1467, 1155.158, .213), '2014Q4': (1482, 1085.262, 396.325 / 1481.587), '2015Q1': (1367, 928.852, 437.846 / 1366.697), '2015Q2': (1434, 1006.462, 427.201 / 1433.663),
     '2015Q3': (1308, 886.185, 421.500 / 1307.685), '2015Q4': (1378, 1024.919, 354.319 / 1379.238), '2016Q1': (1234.5, 913.375, 320.152 / 1233.528)}   # gross in the notice (2014: as shown in the release), net and cancelled share in the release
N = dict(zip(qs('2016Q2', '2026Q3'), [1043.685, 1052.117, 1008.012, 1050.822, 1167.862, 1281, 1451, 1235, 1285, 1174, 1534, 1309, 1320, 1395, 1382, 1673, 1813, 1968, 1752 + 12, 1609, 1662, 1354, 1468, 1495, 1471 + 14, 1396 + 37, 1482,
     1801, 2201, 2213, 2308, 2131, 2539, 2752, 2611, 2167, 2685, 2445, 2760, 2469, 2748, 3037]))
SP = dict(zip(qs('2015Q1', '2026Q3'), [2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 3, 3, 3, 4, 4, 5, 4, 4, 4, 5, 5, 5, 6, 5, 4, 4, 3, 4, 4, 8, 8, 10, 7, 5, 5, 5, 7, 7, 6, 6]))
sh = lambda q: ('gross; no net figure in the notice' if q < '2016Q2' else 'net, all lines (Brazil only)' if q < '2020Q4' else 'net, MRV 1,752 + Urba 12' if q == '2020Q4' else 'net, homes; Pode Entrar city sale inside' if q in ('2023Q4', '2024Q3') else 'net, homes (MRV + Sensia)')
pd.DataFrame([dict(quarter=q, date=date(q, 'previa'), gross=C.get(q, ('',) * 3)[0], net_notice=N.get(q, ''), net_release=C.get(q, ('',) * 3)[1], cancel_share=round(C[q][2], 4) if q in C else '', unit='R$ million, company share', how=sh(q), page=SP.get(q, ''), link=link(q, 'previa')) for q in qs('2014Q1', '2026Q3')]).to_csv(H / 'sales.csv', index=False)
for f in ('revenue', 'balance', 'sales'): x = pd.read_csv(H / f'{f}.csv'); print(f, len(x), 'no date:', list(x[x.iloc[:, 1].isna()].quarter), 'pages:', list(x.page))
