"""Downloads MAA's results press releases (8-K item 2.02, exhibit 99.1) from SEC EDGAR, 2010 on. 7 s apart, generic name (net.py).
Zillow's metro rent index was downloaded once by hand-run command into data/zori_metro.csv."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
D = net.DATA; CIK = 912595
sub = json.loads((D/'submissions.json').read_text()); blocks = [sub['filings']['recent']]
for f in sub['filings'].get('files', []):
    q = D/f['name']
    if not q.exists(): net.fetch('https://data.sec.gov/submissions/'+f['name'], q)
    blocks.append(json.loads(q.read_text()))
L = sorted({(d, a) for b in blocks for f, d, a, i in zip(b['form'], b['filingDate'], b['accessionNumber'], b.get('items', ['']*len(b['form']))) if f == '8-K' and '2.02' in (i or '') and d >= '2010-01-01'})
print(len(L), 'results 8-Ks', flush=True)
for date, acc in L:
    p = D/f'pr_{date}.htm'
    if p.exists(): continue
    base = f'https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace("-", "")}/'
    s, h, b = net.fetch(base)
    if s != 200: print('folder', s, base, flush=True); break
    ex = [x for x in re.findall(r'href="(/Archives/[^"]+?\.htm)"', b.decode('utf-8', 'replace')) if re.search(r'(?i)ex-?99|ex99|exv99|exh99', x) and not re.search(r'(?i)exh992|ex99_?2|ex-99\.?2', x)]
    if not ex: print('no exhibit', base, flush=True); continue
    s, h, b = net.fetch('https://www.sec.gov'+ex[0], p); print(s, len(b), date, flush=True)
    if s != 200: break
print('done')
