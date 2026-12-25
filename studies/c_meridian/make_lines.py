"""data/lines_auto.csv + data/typed.csv -> data/lines.csv (one row per report and column). Prints checks: this year's column against the comparative printed a year later."""
import csv, pathlib
D = pathlib.Path(__file__).resolve().parent / 'data'
PRINTED = dict(m_1412='2015-01-14', m_1506='2015-07-14', m_1512='2016-01-14', m_1606='2016-07-14', m_1612='2017-01-19', m_1706='2017-07-12', m_1712='2018-01-22', m_1806='2018-07-12',
    m_1812='2019-01-16', m_1906='2019-07-11', m_1912='2020-01-15', m_2006='2020-07-22', m_2012='2021-01-27', m_2106='2021-07-16', m_2112='2022-01-21', m_2206='2022-07-15',
    m_2212='2023-01-16', m_2306='2023-07-18', m_2312='2024-01-17', m_2406='2024-07-12', m_2412='2025-01-16', m_2506='2025-07-16', m_2512='2026-01-21', m_2606='2026-07-16')
K = 'ret ret_p nzas deriv whs_p ret_supply cost_retail cost_whs cost_fin bess cost_bess dr gen gen_p acq acq_cost acq_spot closeouts supply cost_all'.split()
T = {}
for f in ('lines_auto.csv', 'typed.csv'):
    for r in csv.DictReader(open(D / f, encoding='utf-8')): 
        if r['line'] in K: T.setdefault(r['report'], {})[r['line']] = (float(r['this_year']), float(r['last_year']))
rows = []
for rep, p in PRINTED.items():
    yy, mm = int(rep[2:4]), rep[4:]; fy = 2000 + yy + (mm == '12')
    for j, y in ((0, fy), (1, fy - 1)):
        rows.append(dict(report=rep[2:] if j == 0 else rep[2:] + 'c', printed=p, span=6 if mm == '12' else 12, year=y, **{k: T[rep][k][j] if k in T[rep] else '' for k in K}))
with open(D / 'lines.csv', 'w', newline='', encoding='utf-8') as h:
    w = csv.DictWriter(h, ['report', 'printed', 'span', 'year'] + K); w.writeheader(); w.writerows(rows)
by = {(r['span'], r['year'], r['report'][-1] == 'c'): r for r in rows}
for (s, y, c), r in by.items():
    need = K[:5] + (['ret_supply', 'cost_retail', 'cost_whs', 'cost_fin'] if r['cost_all'] == '' else ['cost_all']) + ['gen', 'gen_p', 'acq', 'acq_cost']
    if any(r[k] == '' for k in need): print('MISSING', r['report'], [k for k in need if r[k] == ''])
    z = by.get((s, y, True))
    if not c and z:
        d = {k: (r[k], z[k]) for k in K if r[k] != '' and z[k] != '' and r[k] != z[k]}
        if d: print('restated a year later', r['report'], d)
