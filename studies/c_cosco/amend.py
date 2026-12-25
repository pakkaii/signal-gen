"""revenue.csv -> revenue_amended.csv: three base quarters on Chinese rules (frozen_amendment.json). Then score.py runs unchanged on it:  amend.py > out_amended.txt"""
import csv, pathlib, re
H = pathlib.Path(__file__).resolve().parent; R = list(csv.DictReader(open(H / 'revenue.csv', encoding='utf-8'))); C = {r['total']: r for r in csv.DictReader(open(H / 'cumulative.csv', encoding='utf-8'))}; c = lambda k: float(C[k]['value'])
fy = lambda f: float(re.search(r'\n营业收入 ([\d,.]+)', (H / 'data/txt' / f).read_text(encoding='utf-8'))[1].replace(',', '')) / 1e6
L = 'https://www1.hkexnews.hk/listedco/listconews/sehk/'
NEW = {'2013Q4': (fy('extra_20140328_ltn20140328053_c.txt') - c('20139M'), '2014-03-28', '06:24', L + '2014/0328/ltn20140328053_c.pdf'), '2014Q4': (fy('extra_20150326_ltn201503261247_c.txt') - c('20149M'), '2015-03-26', '22:03', L + '2015/0326/ltn201503261247_c.pdf'),
       '2014Q2': (c('20149M') - c('2014Q3') - c('2014Q1'), C['20149M']['date'], C['20149M']['time_hk'], C['20149M']['link'])}
for r in R:
    if r['period'] in NEW: v = NEW[r['period']]; print('amended', r['period'], r['value'], '->', round(v[0], 2)); r.update(value=round(v[0], 2), release_date=v[1], time_hk=v[2], link=v[3], how='Chinese rules, see frozen_amendment.json', page='')
with open(H / 'revenue_amended.csv', 'w', newline='', encoding='utf-8') as h: w = csv.DictWriter(h, list(R[0])); w.writeheader(); w.writerows(R)
if __name__ == '__main__': exec(compile((H / 'score.py').read_text(encoding='utf-8').replace("'revenue.csv'", "'revenue_amended.csv'").replace("'periods.csv'", "'periods_amended.csv'"), str(H / 'score.py'), 'exec'))
