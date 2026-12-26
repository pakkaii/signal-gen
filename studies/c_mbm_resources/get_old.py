"""2012 to 2014: opens the company's own announcement pages in data/list/quarterly.csv and the report files they link to."""
import csv, html, pathlib, re, sys, urllib.parse
from net import fetch
D = pathlib.Path(__file__).resolve().parent / 'data'; B = 'https://mbmr.listedcompany.com'
def get(u, dest):
    s, h, b = fetch(u, dest); print(s, len(b), dest.name, flush=True)
    if s in (401, 403, 429, 503) or not isinstance(s, int): sys.exit('refused: stop')
    return b if s == 200 else b''
get(B + '/misc/slides/MBMR_SLIDES_Q4_2015.pdf', D / 'slides/Q4_2015.pdf')
for y, u, x in csv.reader(open(D / 'list/quarterly.csv', encoding='utf8')):
    if int(y) > 2014 and "31/12/2014" not in x: continue
    d, m, yy = re.search(r'Ended (\d+)/(\d+)/(\d{4})', x).groups(); tag = f'{yy}Q{int(m)//3}' + ('A' if 'Amended' in x else '')
    t = get(B + u, D / f'old/{tag}.html').decode('utf8', 'replace')
    for i, a in enumerate(sorted({html.unescape(a) for a in re.findall(r'href="([^"]+\.pdf[^"]*)"', t, re.I)})):
        r = re.search(r'redirect=([^&]+)', a); a = urllib.parse.unquote(r[1]) if r else a; a = urllib.parse.urljoin(B, a).replace('http://', 'https://')
        print('  ', a)
        if urllib.parse.urlsplit(a).netloc == 'mbmr.listedcompany.com': get(a.replace(' ', '%20'), D / f'old/{tag}_{i}.pdf')
