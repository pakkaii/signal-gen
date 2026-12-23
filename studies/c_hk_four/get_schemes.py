"""Geely's share award and option scheme notices (2021-2026), read only to look for a revenue target. Run after get_lynk.py has finished (one downloader per site)."""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
D = net.DATA; n = 0
for x in json.loads(json.load(open(D / 'list_geely.json', encoding='utf-8'))['result']):
    t = re.sub(r'\s+', ' ', html.unescape(x['TITLE'])); d = x['DATE_TIME']; ymd = d[6:10] + d[3:5] + d[:2]
    if ymd < '20210801' or not re.search('SHARE AWARD SCHEME|GRANT OF OPTIONS|SHARE OPTION SCHEME', t): continue
    s, h, b = net.fetch('https://www1.hkexnews.hk' + x['FILE_LINK'], D / f"geely/schemes/{ymd}_{x['FILE_LINK'].rsplit('/', 1)[1]}"); n += 1; print(s, ymd, t[:80], flush=True)
    if s in (401, 403, 429): sys.exit('refused: stop, not retried')
print('done', n)
