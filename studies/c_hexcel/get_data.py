"""Downloads Hexcel's results press releases (8-K exhibit 99.1) from SEC EDGAR, 2014 on, using the list of results 8-Ks
saved by the Airbus study (../c_airbus/data/hexcel_8k_dates.json). Two requests per filing (folder, exhibit), 7 s apart."""
import sys, json, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
L = [r for r in json.loads((pathlib.Path(__file__).resolve().parent.parent/'c_airbus/data/hexcel_8k_dates.json').read_text()) if r['filing_date'] >= '2014-01-01']
for r in L:
    p = net.DATA/f"pr_{r['filing_date']}.htm"
    if p.exists(): continue
    s, h, b = net.fetch(r['url'])
    if s != 200: print('folder', s, r['url'], flush=True); break
    ex = [x for x in re.findall(r'href="(/Archives/[^"]+?\.htm)"', b.decode('utf-8', 'replace')) if re.search(r'(?i)ex-?99|ex99|exhibit99|dex99', x)]
    if not ex: print('no exhibit', r['url'], flush=True); continue
    s, h, b = net.fetch('https://www.sec.gov'+ex[0], p); print(s, len(b), r['filing_date'], ex[0].rsplit('/', 1)[1], flush=True)
    if s != 200: break
print('done', len(L))
