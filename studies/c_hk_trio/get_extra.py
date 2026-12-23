"""Filings the independent reviewer pointed to. Same fetcher, 10 s apart, stop at any refusal."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
W = {'2023122101280': 'southern', '2022042202556': 'byd', '2025032100503': 'byd',
     '2026042802879': 'gwm', '2025120301707': 'gwm', '2023121201122': 'gwm', '2021052501061': 'gwm', '2020013000839': 'gwm'}      # Great Wall share plans: looked for a revenue floor
for c in ('southern', 'byd', 'gwm'):
    for x in json.loads(json.load(open(net.DATA / f'list_{c}.json', encoding='utf-8'))['result']):
        l, d = x['FILE_LINK'], x['DATE_TIME']; k = l.rsplit('/', 1)[1][:-4]
        if k in W or (c == 'gwm' and d[:10] == '24/01/2021' and l.endswith('.pdf')) or (c == 'southern' and d[:10] == '29/01/2026' and l.endswith('.pdf')):
            if (net.DATA / f'extra/{c}_{d[6:10]}{d[3:5]}{d[:2]}_{k}.pdf').exists(): continue
            s, h, b = net.fetch('https://www1.hkexnews.hk' + l, net.DATA / f'extra/{c}_{d[6:10]}{d[3:5]}{d[:2]}_{k}.pdf'); print(s, c, d, x['TITLE'][:60], flush=True)
            if s in (401, 403, 429): sys.exit('refused: stop, not retried')
