"""Geely's other monthly notices, December 2017 to June 2021: the joint venture's brand (Lynk & Co) is printed by month only in those years. Run after get_data.py has finished (one downloader per site)."""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
D = net.DATA; n = 0
for x in json.loads(json.load(open(D / 'list_geely.json', encoding='utf-8'))['result']):
    t = re.sub(r'\s+', ' ', html.unescape(x['TITLE'])); d = x['DATE_TIME']; ym = d[6:10] + d[3:5]
    if not re.search('sales volume', t, re.I) or not '201712' <= ym <= '202106' or d[3:5] in ('01', '07'): continue
    s, h, b = net.fetch('https://www1.hkexnews.hk' + x['FILE_LINK'], D / f"geely/lynk/{ym}{d[:2]}_{x['FILE_LINK'].rsplit('/', 1)[1]}"); n += 1
    if s != 200: print(s, x['FILE_LINK'], flush=True)
    if s in (401, 403, 429): sys.exit('refused: stop, not retried')
print('done', n)
