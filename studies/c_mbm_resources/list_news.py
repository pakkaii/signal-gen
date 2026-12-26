"""Walks the company's own list of announcements, year by year, following its Next Page links. Keeps the dates and links of quarterly
reports in data/list/quarterly.csv (titles and dates only, no figures)."""
import csv, html, pathlib, re, sys
from net import fetch
D = pathlib.Path(__file__).resolve().parent / 'data/list'; B = 'https://mbmr.listedcompany.com'; out = []
for y in [2014, 2013, 2012, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]:
    path, n = f'/newsroom.html/year/{y}', 0
    while path and n < 8:
        s, h, b = fetch(B + path, D / f'news_{y}_{n}.html')
        if s != 200: print('stop', s, path); sys.exit(1)
        t = b.decode('utf8', 'replace'); path, n = None, n + 1
        for u, x in re.findall(r'(?s)<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', t):
            x = re.sub(r'<[^>]+>|\s+', ' ', html.unescape(x)).strip(); x = re.sub(r'\s+', ' ', x)
            if x == 'Next Page': path = html.unescape(u)
            if re.search('quarter', x, re.I): out.append([y, u, x])
    print(y, n, 'pages', flush=True)
    with open(D / 'quarterly.csv', 'w', newline='', encoding='utf8') as f: csv.writer(f).writerows(out)
