"""Chinese title list of the same company (titles and dates only): looks for early revenue figures (业绩快报 and the like). One request."""
import html, json, re
import net
s, h, b = net.fetch('https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId=97517&documentType=-1&fromDate=20131001&toDate=20261130&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=ZH', net.DATA / 'list_zh.json')
print(s, len(b))
L = json.loads(json.loads(b.decode('utf-8'))['result'])
rx = re.compile('快報|業績|預告|預增|預減|預盈|營業收入|營運|經營數據|收費|費率|價格|合併|收購|出售|轉讓|上市公告|招股|月度|吞吐|會計政策|追溯|重述')
n = 0
for e in sorted(L, key=lambda e: (e['DATE_TIME'][6:10], e['DATE_TIME'][3:5], e['DATE_TIME'][:2])):
    t = ' '.join(html.unescape(re.sub('<.*?>', ' ', e['TITLE'])).split())
    if rx.search(t) and not re.search('業績公告$|吞吐量|中期業績|年度業績|表決結果|理財', t): print(e['DATE_TIME'], t[:90], e['FILE_LINK'].split('/sehk/')[-1]); n += 1
print(n, len(L))
