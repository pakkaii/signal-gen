"""Writes revenue.csv, balance.csv, sales.csv: first-printed figures with date, link and page. Read by machine where the layout allowed (parsed.csv), else typed by hand from the page. No forecast here."""
import csv, pathlib, re
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; TX = H / 'data' / 'txt'
D = {(r['quarter'], r['kind']): r for r in csv.DictReader(open(H / 'dates.csv', encoding='utf-8'))}
FIX = {('2019Q2', 'previa'): '2019-07-10', ('2019Q2', 'release'): '2019-08-12', ('2019Q3', 'release'): '2019-10-31', ('2019Q4', 'release'): '2020-03-09',
       ('2020Q1', 'release'): '2020-05-14', ('2020Q2', 'release'): '2020-08-13', ('2020Q3', 'release'): '2020-11-09'}   # printed on page 1 (Quartr copy); 2020Q1-Q2: day before the results call
date = lambda q, k: FIX.get((q, k)) or D[q, k]['date_inside'] or D[q, k]['date_on_site_list']
def page(q, k, *strings):
    f = TX / f'{q}_{k}.txt'; t = f.read_text(encoding='utf-8') if f.exists() else ''
    for i, part in enumerate(re.split(r'##### page \d+', t)[1:], 1):
        if any(re.search(r'(?<![\d.,])' + re.escape(s) + r'(?![\d]|[.,]\d)', part) for s in strings): return i
    return ''
dot = lambda v: f'{v:,.0f}'.replace(',', '.'); one = lambda v: f'{v:,.1f}'.replace(',', '_').replace('.', ',').replace('_', '.')
Q = [str(p) for p in pd.period_range('2013Q1', '2026Q3', freq='Q')]
par = {r['quarter']: r for r in csv.DictReader(open(H / 'data' / 'parsed.csv', encoding='utf-8'))}
HAND = {'2015Q1': (101779, 316821, 418600, 399820), '2016Q1': (191350, 239642, 430992, 405840), '2016Q2': (182581, 228466, 411047, 383099), '2019Q2': (335248, 56244, 391492, 374504)}
RENET = {'2024Q4': 906.0, '2025Q1': 878.6, '2025Q2': 1045.7, '2025Q3': 1136.4, '2025Q4': 1155.7, '2026Q1': 1124.2, '2026Q2': 1239.0, '2026Q3': 1121.7}   # R$ million, 'Receita Liquida com Venda de Imoveis'
EN = 'https://web.quartr.com/m/documents/4109980'
rows = []
for q in Q:
    f = lambda c: float(par[q][c]) if par[q][c] else None
    re_, sv, gr, net = HAND.get(q) or (f('re'), f('sv'), f('gross'), f('net'))
    if q in RENET: re_ = sv = gr = None
    rows.append(dict(quarter=q, public=date(q, 'release'), re=re_, sv=sv, gross=gr, net=net, re_net=RENET[q] * 1000 if q in RENET else None, unit='R$ thousand',
                     page=24 if q == '2019Q2' else page(q, 'release', dot(net)), page_table=24 if q == '2019Q2' else page(q, 'release', dot(gr)) if gr else page(q, 'release', one(RENET[q])), link=EN if q == '2019Q2' else D[q, 'release']['url']))
pd.DataFrame(rows).to_csv(H / 'revenue.csv', index=False)
B = dict(zip([str(p) for p in pd.period_range('2013Q4', '2017Q4', freq='Q')], [585588, 554600, 562371, 555756, 541465, 508270, 498043, 448774, 425334, 372934, 295977, 252081, 317944, 360825, 443230, 498748, 548094]))
B['2018Q1'] = 626176
M = dict(zip([str(p) for p in pd.period_range('2018Q2', '2026Q3', freq='Q')], [698, 691, 694, 658, 625, 605, 589, 560, 609, 570, 608, 681, 794, 821, 854, 938, 1068, 1135, 1070.6, 1119.3, 1083.7, 1333.0, 1707.8, 1926.4, 2331.3, 2618.3, 2845.4, 3116.2, 3398.1, 3686.2, 3822.3, 4057.9, 4113.9, 3845.5]))
b = []
for q in [str(p) for p in pd.period_range('2013Q4', '2026Q3', freq='Q')]:
    v = B.get(q) or M[q] * 1000; pg = page(q, 'release', dot(v)) if q in B else page(q, 'release', one(M[q])) if q > '2022Q3' else ''
    if q in par and q in M and q != '2019Q2': 
        x = re.findall(r'p(\d+): ' + (f'{M[q]:g}' if M[q] < 1e3 or M[q] != int(M[q]) else f'{M[q]:g}') + ' ', par[q]['bal']); pg = pg or (x[0] if x else '')
    b.append(dict(quarter=q, public=date(q, 'release'), b=v, unit='R$ thousand', page=18 if q == '2019Q2' else pg, link=EN if q == '2019Q2' else D[q, 'release']['url']))
pd.DataFrame(b).to_csv(H / 'balance.csv', index=False)
S = {  # quarter: (R$ thousand, page or None, how)
 '2014Q1': (109494, None, 'Incorporacao row'), '2014Q2': (126866, None, 'Incorporacao row'), '2014Q3': (63466, None, 'Incorporacao row'), '2014Q4': (136715, None, 'Incorporacao row'),
 '2015Q1': (36000, 1, 'text, R$ 36 million'), '2015Q2': (112000, 1, 'text, homes'), '2015Q3': (93000, 1, 'text, homes'), '2015Q4': (104000, 2, 'text, homes'),
 '2016Q1': (118000, 2, 'text'), '2016Q2': (66000, 2, 'text'), '2016Q3': (60000, 2, '94 less 10 land less 24 sale of a whole company (chart and text)'), '2016Q4': (179000, 2, 'text'),
 '2017Q1': (134000, 2, 'text'), '2017Q2': (150000, 2, '262 less 112 Faixa 1 (chart)'), '2017Q3': (169000, 2, 'text; no Faixa 1'), '2017Q4': (171000, 2, '242 less 71 Faixa 1 (text and chart)'),
 '2018Q1': (230000, 2, '365 less 135 Faixa 1'), '2018Q2': (295000, 2, 'text, company share (R$ 319 million at 100%); no Faixa 1'), '2018Q3': (250600, 3, 'only 100% printed: (251 + 20) x 295/319; block sale 230 and Faixa 1 48 left out'), '2018Q4': (334524, None, '375,919 less 41,395 Faixa 1')}
T = {'2019Q1': 253793, '2019Q2': 291204, '2019Q3': 285593, '2019Q4': 322598, '2020Q1': 248005, '2020Q2': 344066, '2020Q3': 368944, '2020Q4': 446741, '2021Q1': 438944, '2021Q2': 515665, '2021Q3': 525002, '2021Q4': 537662,
     '2022Q1': 507991, '2022Q2': 674215, '2022Q3': 682314, '2022Q4': 551492}
m = dict(zip([str(p) for p in pd.period_range('2023Q1', '2026Q3', freq='Q')], [642.9, 733.9, 751.4, 994.4, 1004.2, 1260.1, 1373.0, 1242.9, 1099.8, 1296.4, 1424.4, 1305.1, 1352.0, 1371.6, 1049.3]))
s = []
for q in [str(p) for p in pd.period_range('2014Q1', '2026Q3', freq='Q')]:
    if q in S: v, pg, how = S[q]; pg = pg or page(q, 'previa', dot(375919 if q == '2018Q4' else v))
    elif q in T: v, how = T[q], 'VGV Liquido Contratado, company share'; pg = page(q, 'previa', dot(v)) or (3 if q == '2019Q2' else '')
    else: v, how = m[q] * 1000, 'VGV Liquido Contratado, company share'; pg = page(q, 'previa', one(m[q]))
    s.append(dict(quarter=q, date=date(q, 'previa'), s=v, unit='R$ thousand', how=how, page=pg, link=D[q, 'previa']['url']))
pd.DataFrame(s).to_csv(H / 'sales.csv', index=False)
R = pd.read_csv(H / 'revenue.csv').set_index('quarter')
print('no page:', [(n, list(pd.read_csv(H / n).query('page!=page').quarter)) for n in ('revenue.csv', 'balance.csv', 'sales.csv')], list(R[R.page_table.isna()].index))
for q in Q[1:]:   # each report's own printed last-quarter and year-ago revenue against the first print
    p = pd.Period(q, 'Q')
    for c, k in (('pq_net', p - 1), ('py_net', p - 4)):
        if par[q][c] and str(k) in R.index and abs(float(par[q][c]) - R.net[str(k)]) > 1: print('restated later:', k, R.net[str(k)], '->', par[q][c], 'in', q)
print(R[['public', 're', 'sv', 'gross', 'net', 're_net']].isna().sum().to_dict())
