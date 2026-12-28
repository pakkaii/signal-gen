"""Checks data/reported.csv: second readings, sums of the year against the printed year totals. Prints counts only."""
import csv; from net import DATA
r = {x['quarter']: x for x in csv.DictReader(open(DATA/'reported.csv', encoding='utf-8'))}
s = [x for x in r.values() if x['second_reading']]; print('second readings', len(s), 'equal', sum(x['wind'] == x['second_reading'] for x in s), '| of the counted quarters', sum(q >= '2024' or q in ('2019Q3', '2019Q4') for q in (x['quarter'] for x in s)))
Y = {k: float(v) for k, v in (l.strip().split(',') for l in open(DATA/'years.csv') if l[:2] == '20')}
for y, t in Y.items(): d = sum(float(r[y+'Q%d' % i]['wind']) for i in range(1, 5))-t; print(y, 'four quarters less the printed year, GWh:', round(d, 1))
