"""Writes kion.csv: KION Group revenue per quarter, EUR million, as printed in that quarter's own report (read through Quartr, the owner's standing permission).
prior = the same quarter a year earlier as printed in the same report, given only where KION had restated it (2018: IFRS 15 and 16). release = date printed on KION's own slides where seen, else the date of the results call."""
import csv
B = 'https://web.quartr.com/m/documents/'
Q = '''2015Q1 1164.8 1088.9 2015-05-07? 2342456
2015Q2 1256.0 1144.4 2015-08-06 2342453
2015Q3 1236.5 1139.0 2015-11-05? 2342451
2015Q4 1440.7 - 2016-03-17 2342449
2016Q1 1220.6 - 2016-04-27 2342445
2016Q2 1343.8 - 2016-07-27 2342443
2016Q3 1283.2 - 2016-10-27 2342441
2016Q4 1739.5 - 2017-03-02 2342439
2017Q1 1811.4 - 2017-04-27 2342433
2017Q2 2016.4 - 2017-07-26 2342431
2017Q3 1847.4 - 2017-10-26 2342426
2017Q4 1978.3 - 2018-03-01 2342424
2018Q1 1843.3 1801.0 2018-04-26 2342420
2018Q2 2031.1 2001.3 2018-07-26 2342417
2018Q3 1895.9 1832.4 2018-10-25 2342415
2018Q4 2225.5 - 2019-02-28 2342409
2019Q1 2083.4 - 2019-04-25 2342404
2019Q2 2280.7 - 2019-07-25 2342396
2019Q3 2160.0 - 2019-10-24 2342393
2019Q4 2282.3 - 2020-03-03 2342238
2020Q1 2027.7 - 2020-04-27 2342233
2020Q2 1899.6 - 2020-07-30 2342212
2020Q3 2072.9 - 2020-10-29 2342179
2020Q4 2341.0 - 2021-03-02 2603149
2021Q1 2375.1 - 2021-04-28 1879836
2021Q2 2592.8 - 2021-07-29 110767
2021Q3 2565.8 - 2021-10-26 113449
2021Q4 2760.6 - 2022-03-03 2603144
2022Q1 2734.5 - 2022-04-28 2603158
2022Q2 2802.2 - 2022-07-28 130583
2022Q3 2706.4 - 2022-10-27 1768054
2022Q4 2892.5 - 2023-03-02 138848
2023Q1 2781.0 - 2023-04-27 155630
2023Q2 2836.4 - 2023-07-27 194350
2023Q3 2729.9 - 2023-10-26 249958
2023Q4 3086.0 - 2024-02-29 2342165
2024Q1 2859.1 - 2024-04-25 358361
2024Q2 2877.1 - 2024-07-31 2603180
2024Q3 2699.2 - 2024-10-30 1761042
2024Q4 3068.0 - 2025-02-27 2603142
2025Q1 2788.1 - 2025-04-30 1912814
2025Q2 2708.2 - 2025-07-30 2041544
2025Q3 2704.0 - 2025-10-30 2213744
2025Q4 3097.0 - 2026-02-26 2931604
2026Q1 2771.4 - 2026-04-30 3272895
2026Q2 2915.9 - 2026-07-30 3671121
2026Q3 2834.7 - 2026-10-29 3671126'''
SHOWN = {'2015Q2', '2015Q4', '2016Q1', '2016Q2', '2016Q3', '2016Q4', '2017Q1', '2017Q2', '2017Q3', '2017Q4', '2018Q1', '2018Q2', '2018Q3', '2018Q4', '2019Q1', '2019Q2', '2019Q3', '2019Q4', '2023Q1', '2023Q4', '2024Q1', '2024Q2', '2024Q3', '2024Q4', '2025Q3', '2025Q4', '2026Q2'}
rows = [['2014Q1', 1088.9, '', '', 'year-ago column', B + '2342456', 'as printed a year later'], ['2014Q2', 1144.4, '', '', 'year-ago column', B + '2342453', 'as printed a year later'],
        ['2014Q3', 1139.0, '', '', 'year-ago column', B + '2342451', 'as printed a year later'], ['2014Q4', round(4678 - 3372.3, 1), '', '', 'year less nine months', B + '2342448', 'year 4,678 as printed on the March 2016 slides']]
for l in Q.split('\n'):
    q, v, p, d, u = l.split(); shown = q in SHOWN
    rows.append([q, float(v), '' if p == '-' else float(p), d.strip('?'), 'printed on the slides' if shown else 'unverified' if '?' in d else 'date of the results call (Quartr)', B + u, ''])
with open('kion.csv', 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h); w.writerow(['quarter', 'revenue', 'prior', 'release', 'release_shown_by', 'link', 'note']); w.writerows(rows)
print(len(rows))
