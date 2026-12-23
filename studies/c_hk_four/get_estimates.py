"""China Eastern's 'results estimate' notices (2022-2026), missed by get_data.py's title filter ('estimated' only) and found by the reviewer; opened to see whether they print revenue. Also lists any other title that looks like early results, for all four companies."""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
D = net.DATA; have = {p.name.split('_', 1)[1] for p in D.rglob('*.pdf') if '_' in p.name}
for c in ('geely', 'cathay', 'airchina', 'eastern'):
    for x in json.loads(json.load(open(D / f'list_{c}.json', encoding='utf-8'))['result']):
        t = re.sub(r'\s+', ' ', html.unescape(x['TITLE'])); d = x['DATE_TIME']; ymd = d[6:10] + d[3:5] + d[:2]; f = x['FILE_LINK'].rsplit('/', 1)[1]
        if ymd < '20100101' or f in have: continue
        if c == 'eastern' and re.search('RESULTS ESTIMATE', t, re.I) and ymd > '20150101':
            s, h, b = net.fetch('https://www1.hkexnews.hk' + x['FILE_LINK'], D / f'eastern/alerts/{ymd}_{f}'); print(s, c, ymd, t[:90], flush=True)
            if s in (401, 403, 429): sys.exit('refused: stop, not retried')
        elif re.search(r'estimat|preliminary|unaudited|profit (alert|warning)|loss|inside information|results|trading|business update|operating data|express|key (financial|operating)', t, re.I) and not re.search(r'traffic|poll|voting|meeting|board|sales volume|briefing|dividend', t, re.I): print('not opened', c, ymd, t[:110])
