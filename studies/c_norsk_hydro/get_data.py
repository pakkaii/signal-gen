"""Downloads Norsk Hydro's quarterly results: the yearly report zips for 2012 to 2017, and for later quarters each results news page
and the report and presentation PDFs it links. One request at a time, 7 s apart (robots.txt asks for 5)."""
import sys, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
D = net.DATA; W = 'https://www.hydro.com'
prev = (H := pathlib.Path(__file__).resolve().parent.parent/'idea_scout'/'data'/'notes')
zips = sorted(set(re.findall(r'href="(/globalassets/06-investors/reports-and-presentations/reports/(\d{4})\.zip[^"]*)"', (prev/'comb_hydro_prev.html').read_text(encoding='utf-8', errors='replace'))))
for l, y in zips:
    if int(y) < 2012: continue
    p = D/'zips'/f'{y}.zip'; p.parent.mkdir(parents=True, exist_ok=True)
    s, h, b = net.fetch(W+l, p); print('zip', y, s, len(b), flush=True)
    if s in (401, 403, 429): sys.exit('refused')
news = sorted(set(re.findall(r'href="(/en/global/media/news/20\d\d/[^"]*quarter[^"]*/)"', (prev/'combos_hydro_qr.html').read_text(encoding='utf-8', errors='replace'))))
for l in news:
    slug = l.rstrip('/').rsplit('/', 1)[1]; p = D/'news'/(l.split('/')[5]+'_'+slug[:60]+'.html'); p.parent.mkdir(parents=True, exist_ok=True)
    s, h, b = net.fetch(W+l, p); print('news', slug[:50], s, len(b), flush=True)
    if s in (401, 403, 429): sys.exit('refused')
    if s != 200: continue
    for pdf in sorted(set(re.findall(r'href="(/globalassets/06-investors/reports-and-presentations/quarterly-reports/[^"]+\.pdf)[^"]*"', b.decode('utf-8', 'replace')))):
        q = D/'pdf'/pdf.rsplit('/', 1)[1]; q.parent.mkdir(parents=True, exist_ok=True)
        s2, h2, b2 = net.fetch(W+pdf, q); print('   pdf', q.name, s2, len(b2), flush=True)
        if s2 in (401, 403, 429): sys.exit('refused')
print('done')
