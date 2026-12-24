"""Typed company figures -> printed.csv and dates.csv, with checks against the saved documents. fy = year in which the financial year ends.
Rows: (document date, document, fy, months, sales year to date, year-ago sales printed beside it or None, forecast for the year, half-year forecast)."""
import glob, pathlib, re
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent; U = 'https://www.nagoya-chusui.co.jp/'
R = [('2014-11-13', '188', 2015, 6, 19910, 19165, 41800, None), ('2015-02-13', '183', 2015, 9, 32209, 31517, 41800, None), ('2015-05-15', '181', 2015, 12, 41693, 40778, 42600, 20300),
 ('2015-08-10', '157', 2016, 3, 10004, 9708, 42600, 20300), ('2015-11-13', '155', 2016, 6, 20124, 19910, 42000, None), ('2016-02-10', '152', 2016, 9, 32453, 32209, 42000, None), ('2016-05-12', '150', 2016, 12, 41659, 41693, 42000, 20200),
 ('2016-08-12', '146', 2017, 3, 9810, 10004, 42000, 20200), ('2016-11-11', '144', 2017, 6, 19722, 20124, 41000, None), ('2017-02-10', '142', 2017, 9, 32015, 32453, 41000, None), ('2017-05-15', '865', 2017, 12, 41296, 41659, 41000, 19500),
 ('2017-08-09', '929', 2018, 3, 10007, 9810, 41000, 19500), ('2017-11-13', '964', 2018, 6, 20070, 19722, 41000, None), ('2018-02-09', '988', 2018, 9, 32227, 32015, 41000, None), ('2018-05-11', '1001', 2018, 12, 41387, 41296, 41400, 20000),
 ('2018-08-10', '1039', 2019, 3, 9723, 10007, 41400, 20000), ('2018-11-13', '1063', 2019, 6, 19486, 20070, 40500, None), ('2019-02-14', '1093', 2019, 9, 31874, 32227, 40500, None), ('2019-05-13', '1126', 2019, 12, 40956, 41387, 41000, 19500),
 ('2019-08-09', '1137', 2020, 3, 9746, 9723, 41000, 19500), ('2019-11-11', '1176', 2020, 6, 19357, 19486, 41000, None), ('2020-02-14', '1207', 2020, 9, 31246, 31874, 41000, None), ('2020-05-14', '1216', 2020, 12, 40221, 40956, None, None),
 ('2020-08-12', '1268', 2021, 3, 8989, 9746, None, None), ('2020-11-13', '1317', 2021, 6, 19098, 19357, 40200, None), ('2021-02-15', '1340', 2021, 9, 31663, 31246, 40200, None), ('2021-05-17', '1373', 2021, 12, 40840, 40221, 32300, None),
 ('2021-08-13', '1401', 2022, 3, 8198, 8989, 32300, None), ('2021-11-15', '1462', 2022, 6, 17273, 19098, 32300, None), ('2022-02-14', '1485', 2022, 9, 28119, 31663, 32300, None), ('2022-05-13', '1578', 2022, 12, 35533, 40840, 35550, None),
 ('2022-08-12', '1606', 2023, 3, 8430, 8198, 35550, None), ('2022-11-14', '1683', 2023, 6, 17057, 17273, 35550, None), ('2023-02-14', '1720', 2023, 9, 27862, 28119, 35550, None), ('2023-05-12', '1745', 2023, 12, 35930, 35533, 36000, None),
 ('2023-08-10', '1781', 2024, 3, 9123, 8430, 36000, None), ('2023-11-14', '1803', 2024, 6, 18302, 17057, 36000, None), ('2024-04-15', '1882', 2024, 9, 28672, 26997, 36000, None), ('2024-05-14', '1910', 2024, 12, 36146, 34890, 36200, None),
 ('2024-08-13', '1943', 2025, 3, 8806, 8909, 36200, None), ('2024-11-14', '1970', 2025, 6, 18039, 17993, 36200, None), ('2025-02-14', '1989', 2025, 9, 28679, 28672, 36200, None), ('2025-05-13', '2014', 2025, 12, 36760, 36146, 35760, None),
 ('2025-08-12', '2049', 2026, 3, 8653, 8806, 35760, None), ('2025-11-14', '2067', 2026, 6, 17743, 18039, 35760, None), ('2026-02-13', '2091', 2026, 9, 29008, 28679, 35760, None), ('2026-05-15', '2148', 2026, 12, 37400, 36760, 37400, None),
 ('2026-08-13', '2178', 2027, 3, 9789, 8653, 37400, None), ('2026-11-13', '2217', 2027, 6, 19470, 17743, 37400, None)]
OLD = [('2021-08-13', '1401', 3, 9794), ('2021-11-15', '1462', 6, 20239), ('2022-02-14', '1485', 9, 33014), ('2022-05-13', '1578', 12, 42004)]      # year to March 2022 on the old sales rule
# corrections of 15 April 2024 (fictitious and circular trades taken out), notice 1871, thousand yen: (fy, months, before, after)
FIX = [(2019, 12, 40956564, 40888752), (2020, 12, 40221087, 39950029), (2021, 12, 40840299, 40445929), (2022, 3, 8198577, 8034638), (2022, 6, 17273950, 16969558), (2022, 9, 28119803, 27653813), (2022, 12, 35533363, 34858468),
 (2023, 3, 8430398, 8100425), (2023, 6, 17057085, 16452492), (2023, 9, 27862919, 26997433), (2023, 12, 35930353, 34890991), (2024, 3, 9123183, 8909661), (2024, 6, 18302222, 17993251)]
rows = []; have = {}; by = {}
def add(fy, span, item, date, value, src): rows.append((fy, span, item, date, value, src))
def text(date, n):
    f = glob.glob(str(H / f'data/co/{date}_{n}_*.pdf')); assert len(f) == 1, (date, n, f)
    with pdfplumber.open(f[0]) as d:
        t = [p.extract_text() or '' for p in d.pages[:5]]; return '\n'.join(t) if len(t[0]) > 100 else ''
scans = []; cor = {(a, b): v // 1000 for a, b, _, v in FIX}; t = text('2024-04-15', '1871')
for a, b, x, y in FIX: assert f'{x:,} {y:,}' in t, (a, b); assert have.get((a, b)) is None
for date, n, fy, m, v, ago, fc, half in R:
    src = U + n + '.html'; t = text(date, n)
    if date == '2024-04-15':      # the corrections came out the same day as this document
        for (a, b), w in cor.items(): add(a, b, 'sales', date, w, U + '1871.html'); have[a, b] = w
    if not t: scans.append(date)      # image only: read by eye from data/scan, and checked against the next year's comparative below
    else:
        for w in (v, ago, fc, half): assert w is None or f'{w:,}' in t, (date, w)
        g = re.search(r'(?:第[1-4１-４]四半期|月期|中間期) ' + f'{v:,}' + r' (△?[\d.]+|－|―)', t); assert g, date
        if g[1] not in '－―': assert abs((v / ago - 1) * 100 - float(g[1].replace('△', '-'))) < .1 or abs(v / ago - 1) * 100 < .1, (date, g[1], (v / ago - 1) * 100)
    add(fy, m, 'sales', date, v, src); have[fy, m] = v
    if have.get((fy - 1, m)) != ago:
        print(date, 'year-ago figure', ago, 'against', have.get((fy - 1, m)), 'printed before'); add(fy - 1, m, 'sales', date, ago, src); have[fy - 1, m] = ago
    y = fy + 1 if m == 12 else fy
    if fc: add(y, 12, 'forecast', date, fc, src)
    if half: add(y, 6, 'forecast', date, half, src)
    by[fy, m] = date
add(2022, 12, 'forecast_growth', '2021-05-17', -4.2, U + '1373.html'); assert '32,300 △4.2' in text('2021-05-17', '1373')
add(2019, 12, 'forecast', '2019-05-07', 40956, U + '1121.html')
for d, n, m, v in OLD: assert f'{v:,}百万円' in text(d, n); add(2022, m, 'old_basis', d, v, U + n + '.html')
P = pd.DataFrame(rows, columns=['fy', 'span', 'item', 'date', 'value', 'source']).sort_values(['fy', 'span', 'item', 'date'], kind='stable'); P.to_csv(H / 'printed.csv', index=False, lineterminator='\n')
print(len(P), 'rows; image-only documents read by eye:', scans)
page = {'2025Q4': '2026-01-16', '2026Q1': '2026-04-14', '2026Q2': '2026-07-15', '2026Q3': '2026-10-09'}      # update dates printed on the city's pages; all earlier pages carry the 2025 move of the site
out = []
for q in pd.period_range('2015Q4', '2026Q3', freq='Q'):
    fy, m = (q.year, 12) if q.quarter == 1 else (q.year + 1, 3 * (q.quarter - 1)); s = str(q)
    out.append((s, page.get(s) or str((q.end_time.normalize() + pd.Timedelta(days=25)).date()), 'page' if s in page else 'assumed 25 days', '2019-05-07' if s == '2019Q1' else by[fy, m], by[fy, m]))
pd.DataFrame(out, columns=['quarter', 'forecast_date', 'forecast_date_basis', 'results_date', 'document_date']).to_csv(H / 'dates.csv', index=False, lineterminator='\n')
