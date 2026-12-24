"""List of MIDF's public research notes on car companies, by year. Titles and links only."""
import re, html, csv, net
seen = {}
for tid in (81,):
    for y in range(2014, 2027):
        for pg in range(0, 12):
            u = f'https://www.midf.com.my/reports?field_date_year_value={y}&term_node_tid_depth={tid}' + (f'&page={pg}' if pg else '')
            s, h, b = net.fetch(u, net.DATA / f'midf_list/{tid}_{y}_{pg}.html')
            if s != 200: raise SystemExit(f'{u} {s}')
            t = b.decode('utf8', 'replace'); n = 0
            for m in re.finditer(r'(?s)<h2[^>]*>(.*?)</h2>\s*<a href="([^"]+\.pdf)"', t):
                n += 1; seen.setdefault(m[2], (y, tid, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m[1]))).strip()))
            print(tid, y, pg, n, flush=True)
            if 'rel="next"' not in t: break
with open(net.DATA / 'midf_list.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['year', 'tid', 'title', 'url']); [w.writerow([*v, k]) for k, v in seen.items()]
print('DONE', len(seen))
