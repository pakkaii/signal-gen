"""Downloads (1) NOAA CPC propane-weighted daily heating degree days, 1981 on, and (2) Suburban Propane's results press releases
(8-K item 2.02, exhibit 99.1) from SEC EDGAR, 2008 on. One request at a time per host, 7 s apart, generic name (net.py)."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
D = net.DATA
for y in range(2007, 2027):
    for f in ('BottledTankLPGas', ):
        p = D/f'lpg_{y}.txt'
        if y == 2026 or not p.exists():
            s, h, b = net.fetch(f'https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_data/{y}/{f}.Heating.txt', p, refresh=(y == 2026)); print('noaa', y, s, len(b), flush=True)
CIK = 1005210; p = D/'submissions.json'
if not p.exists():
    s, h, b = net.fetch(f'https://data.sec.gov/submissions/CIK{CIK:010d}.json', p); print('submissions', s, flush=True)
sub = json.loads(p.read_text()); blocks = [sub['filings']['recent']]
for f in sub['filings'].get('files', []):
    q = D/f['name']
    if not q.exists(): net.fetch('https://data.sec.gov/submissions/'+f['name'], q)
    blocks.append(json.loads(q.read_text()))
L = []
for b in blocks:
    for form, date, acc, items in zip(b['form'], b['filingDate'], b['accessionNumber'], b.get('items', ['']*len(b['form']))):
        if form == '8-K' and '2.02' in (items or '') and date >= '2008-01-01': L.append((date, acc))
print(len(L), 'results 8-Ks', flush=True)
for date, acc in sorted(L):
    p = D/f'pr_{date}.htm'
    if p.exists(): continue
    base = f'https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace("-", "")}/'
    s, h, b = net.fetch(base)
    if s != 200: print('folder', s, base, flush=True); break
    ex = [x for x in re.findall(r'href="(/Archives/[^"]+?\.htm)"', b.decode('utf-8', 'replace')) if re.search(r'(?i)ex-?99|ex99|dex99|exv99', x)]
    if not ex: print('no exhibit', base, flush=True); continue
    s, h, b = net.fetch('https://www.sec.gov'+ex[0], p); print(s, len(b), date, flush=True)
    if s != 200: break
print('done')
