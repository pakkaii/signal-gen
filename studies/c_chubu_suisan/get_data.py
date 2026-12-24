"""Downloads after the choices were fixed. get_data.py city: yearly by-wholesaler files 2014 to 2025, monthly ones for 2026 and for past quarter-end months.
get_data.py company: every results document and forecast notice linked from the saved company posts. All into data/ (local only)."""
import html, re, sys, urllib.parse
from net import fetch, DATA
from get_pages import links
sys.stdout.reconfigure(encoding='utf-8'); BASE = 'https://www.city.nagoya.jp/kurashi/shisetsu/1037173/1016131/1034822/1016141/1034823/x.html'
def get(url, dest):
    s, h, b = fetch(url, DATA / dest); print(s, dest, len(b))
    if s in (401, 403, 418, 429): sys.exit('refused ' + url)
if sys.argv[1] == 'city':
    for f in sorted((DATA / 'pages').glob('year_*.html')):
        y = int(f.stem[5:])
        if y < 2014: continue
        u = [x for x, t in links(f.read_text(encoding='utf-8'), BASE) if re.search(r'f05_\w+\.xlsx?$', x)]; assert len(set(u)) == 1, (y, u); get(u[0], f'city/y{y}.xlsx')
    idx = (DATA / 'pages/months_2026.html').read_text(encoding='utf-8')
    for u, t in links(idx, BASE):
        k = re.match(r'令和8年(\d+)月名古屋市中央卸売市場月別取扱高', t)
        if k: get(u.replace('/1034823/', '/1034825/') if '/1034823/' in u else u, f'pages/month_2026{int(k[1]):02d}.html')
    for f in sorted((DATA / 'pages').glob('month_*.html')):
        u = sorted({x for x, t in links(f.read_text(encoding='utf-8'), BASE.replace('1034823', '1034825/a')) if '水産物の卸売業者別' in t or re.search(r'b04_\w+\.xlsx?$', x)})
        x = [v for v in u if v.endswith(('xlsx', 'xls'))] or u
        if x: get(x[0], f'city/m{f.stem[6:]}.' + x[0].rsplit('.', 1)[1])
        else: print('no file on', f.name)
else:
    for l in (DATA / 'company_posts.txt').read_text(encoding='utf-8').split('\n'):
        d, u, t = l.split('\t'); p = (DATA / 'co' / ('post_' + u.rsplit('/', 1)[1])).read_text(encoding='utf-8')
        for i, x in enumerate(sorted(set(re.findall(r'https?://www\.nagoya-chusui\.co\.jp/wp-content/uploads/[^"]+?\.pdf', p)))): get(x, f'co/{d}_{u.rsplit("/", 1)[1][:-5]}_{i}.pdf')
