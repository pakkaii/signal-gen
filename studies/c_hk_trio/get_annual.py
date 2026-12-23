"""Great Wall's annual reports for 2012 to 2019, only to look for a revenue target (the results announcements give sales-volume targets only). Same fetcher, 10 s apart, stop at any refusal."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
for x in json.loads(json.load(open(net.DATA / 'list_gwm.json', encoding='utf-8'))['result']):
    t = re.sub(r'\s+', ' ', x['TITLE']).strip(); d = x['DATE_TIME']
    if re.fullmatch(r'201[2-9] ?Annual Report', t, re.I):
        s, h, b = net.fetch('https://www1.hkexnews.hk' + x['FILE_LINK'], net.DATA / f"gwm/annual/{d[6:10]}{d[3:5]}{d[:2]}.pdf"); print(s, t, flush=True)
        if s in (401, 403, 429): sys.exit('refused: stop, not retried')
