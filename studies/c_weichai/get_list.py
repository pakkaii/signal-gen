"""HKEXnews title lists for Weichai Power (2338, stock id 7223). Owner-reported permission of 21 Dec 2026. Two requests."""
import net
for lang, out in (('E', 'list_en.json'), ('ZH', 'list_zh.json')):
    s, h, b = net.fetch(f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId=7223&documentType=-1&fromDate=20120601&toDate=20261225&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=9000&lang={lang}', net.DATA / out)
    print(lang, s, len(b))
