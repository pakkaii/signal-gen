"""Four of Guoco's own short notices about a subsidiary's results, to see whether they name a group total (HKEXnews, permission reported by the owner)."""
import html, json, re, net
R = json.loads(json.load(open(net.DATA / 'list.json', encoding='utf-8'))['result']); n = 0
for x in R:
    t = html.unescape(x['TITLE']); d = x['DATE_TIME']
    if (d[:10] in ('29/01/2026', '29/08/2025', '31/01/2019', '09/02/2012') and re.match('Announcement of', t)) or (d[:10] == '27/11/2025' and 'Voluntary' in t) or (d[:10] == '10/07/2025' and 'Voluntary' in t):
        s, _, b = net.fetch('https://www1.hkexnews.hk' + x['FILE_LINK'], net.DATA / 'sub' / (x['NEWS_ID'] + '.pdf')); print(d[:10], t[:90], s)
        if s != 200: break
