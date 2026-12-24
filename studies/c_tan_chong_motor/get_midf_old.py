"""List of MIDF notes 2014 to 2021 (the car filter is empty before 2022). Titles and links only. A year is left three pages after its last Tan Chong hit: a year's notes on one company sit together."""
import re, sys, net
for y in map(int, sys.argv[1:]):
    hit = None
    for pg in range(0, 110):
        s, h, b = net.fetch(f'https://www.midf.com.my/reports?field_date_year_value={y}&term_node_tid_depth=All' + (f'&page={pg}' if pg else ''), net.DATA / f'midf_list/All_{y}_{pg}.html')
        if s != 200: raise SystemExit(f'{y} {pg} {s}')
        t = b.decode('utf8', 'replace')
        for u in re.findall(r'<a href="([^"]+\.pdf)"', t):
            if re.search(r'(?i)tan.{0,3}chong|tcm|tchong', u): hit = pg; print(y, pg, u, flush=True)
        if 'rel="next"' not in t or (hit is not None and pg >= hit + 3): print(y, 'left at page', pg, flush=True); break
print('DONE')
