"""Pages that list the documents (no figures): city year pages, city month pages of quarter-end months, company posts of results.
Run: get_pages.py city | company"""
import html, pathlib, re, sys, urllib.parse
from net import fetch, DATA
sys.stdout.reconfigure(encoding='utf-8')
B = 'https://www.city.nagoya.jp/kurashi/shisetsu/1037173/1016131/1034822/1016141/'
def get(url, dest):
    s, h, b = fetch(url, DATA / dest)
    if s in (401, 403, 418, 429): sys.exit(f'refused {s} {url}')
    if s != 200: print('!!', s, url); return ''
    return b.decode('utf-8', 'replace')
def links(page, base):
    for h, t in re.findall(r'(?s)<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', page): yield urllib.parse.urljoin(base, html.unescape(h)), html.unescape(re.sub(r'<[^>]+>|\s+', '', t))
if __name__ != '__main__': pass
elif sys.argv[1] == 'city':
    seen = set()
    for u, t in links(get(B + '1034823/index.html', 'city_yearidx.html'), B + '1034823/index.html'):
        m = re.match(r'(令和|平成)(元|\d+)年名古屋市中央卸売市場取扱高', t)
        if m and u not in seen:
            seen.add(u); y = (2018 if m[1] == '令和' else 1988) + (1 if m[2] == '元' else int(m[2]))
            if 2013 <= y: get(u, f'pages/year_{y}.html')
    for u, t in links(get(B + '1034825/index.html', 'city_monthidx.html'), B + '1034825/index.html'):
        m = re.match(r'(令和|平成)(元|\d+)年名古屋市中央卸売市場月別取扱高', t)
        if m and u not in seen:
            seen.add(u); y = (2018 if m[1] == '令和' else 1988) + (1 if m[2] == '元' else int(m[2]))
            if y < 2014: continue
            p = get(u, f'pages/months_{y}.html')
            for u2, t2 in links(p, u):
                k = re.match(r'(令和|平成)(元|\d+)年(\d+)月名古屋市中央卸売市場月別取扱高', t2)
                if k and u2 not in seen and int(k[3]) in (3, 6, 9, 12): seen.add(u2); get(u2, f'pages/month_{y}{int(k[3]):02d}.html')
else:
    p = (DATA / 'company_ir.html').read_text(encoding='utf-8')
    t = re.sub(r'(?s)<(script|style).*?</\1>', '', p)
    t = html.unescape(re.sub(r'<[^>]+>', '\n', re.sub(r'<a[^>]+href="([^"]+)"[^>]*>', r'\n[\1]\n', t)))
    L = [x.strip() for x in t.split('\n') if x.strip()]; out = []
    for i, x in enumerate(L[:-2]):
        d = re.fullmatch(r'(\d{4})年(\d+)月(\d+)日', x)
        if d and L[i + 1].startswith('['): out.append((f'{d[1]}-{int(d[2]):02d}-{int(d[3]):02d}', L[i + 1][1:-1], L[i + 2]))
    want = [o for o in out if re.search('決算短信|業績予想|予想と', o[2])]
    print(len(out), 'posts,', len(want), 'wanted')
    (DATA / 'company_posts.txt').write_text('\n'.join('\t'.join(o) for o in want), encoding='utf-8')
    for d, u, t in want: get(u, 'co/post_' + u.rsplit('/', 1)[1])
