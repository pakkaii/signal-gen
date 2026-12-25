"""HKEXnews title lists: Legend Holdings (3396, stock id 126186) and Lenovo Group (992, stock id 2325). Owner-reported permission of 21 Dec 2026. Two requests."""
import net
for i, a, out in ((126186, '20150601', 'list_legend.json'), (2325, '20140101', 'list_lenovo.json')):
    s, h, b = net.fetch(f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={i}&documentType=-1&fromDate={a}&toDate=20261225&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=9000&lang=E', net.DATA / out)
    print(i, s, len(b))
