"""Shenhua group revenue, RMB million, cumulative, as first printed (read from the text of each filing and checked against the prior-year column a year later).
again = the same cumulative figure on the basis of the later document when the full-year (or half-year) document had moved to a new basis. -> revenue_shenhua.csv"""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent
C = {2009: (27157, 57083, 88153, 121312), 2010: (32805, 69731, 110013, 152063), 2011: (47389, 100692, 153631, 208197), 2012: (59526, 121468, 178367, 250260),
     2013: (60039, 127226, 197467, 283797), 2014: (60929, 129197, 190442, 248360), 2015: (39911, 87783, 131446, 177065), 2016: (39402, 78723, 124803, 183127),
     2017: (61062, 120518, 182535, 248746), 2018: (62979, 127380, 194084, 264101), 2019: (57011, 116365, 177849, 241871), 2020: (51077, 105016, 166103, 233263),
     2021: (67608, 143979, 232949, 335216), 2022: (83902, 165579, 250489, 344533), 2023: (87042, 169442, 252467, 343074), 2024: (87647, 168078, 253899, 338375),
     2025: (69585, 138109, 213151, 294916), 2026: (70397, 189338, 296031, None)}
AGAIN = {(2013, 3): 199703, (2015, 3): 134814}          # nine months on the full year's basis, printed one year later
NOTE = {'2013Q4': 'full year on a new basis (2012 was restated from 250,260 to 254,575); nine months taken as reprinted in October 2014', '2015Q4': 'full year includes a business bought in October 2015; nine months taken as reprinted in October 2016',
        '2026Q2': 'MIXED: half-year includes the businesses taken over in March 2026 from January; first quarter does not'}
ix = [e for e in json.load(open(H / 'data/index.json', encoding='utf-8')) if e['company'] == 'shenhua' and e['kind'] == 'results']
def date(y, k):                                                          # first document that prints the figure
    a, b = [(f'{y}-04-01', f'{y}-05-05'), (f'{y}-07-01', f'{y}-09-05'), (f'{y}-10-01', f'{y}-11-05'), (f'{y+1}-01-01', f'{y+1}-04-03')][k - 1]
    e = min((e for e in ix if a <= e['date'] <= b), key=lambda e: e['date']); return e['date'], e['file']
if __name__ == '__main__':
    w = csv.writer(open(H / 'revenue_shenhua.csv', 'w', newline='', encoding='utf-8')); w.writerow('quarter results_date actual asof_input file note'.split())
    for y, v in C.items():
        for k in range(1, 5):
            if v[k - 1] is None: continue
            p = 0 if k == 1 else v[k - 2]; q = AGAIN.get((y, k - 1), p); d, f = date(y, k)
            w.writerow([f'{y}Q{k}', d, v[k - 1] - (0 if k == 1 else q), v[k - 1] - p, f.split('/')[-1], NOTE.get(f'{y}Q{k}', '')])
