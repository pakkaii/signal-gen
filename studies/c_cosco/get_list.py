"""HKEXnews title lists for the parent (1919, stock id 9217) and OOIL (0316, stock id 558). Owner-reported permission of 21 Dec 2026. Two requests."""
import net
for n, i in (('parent', 9217), ('ooil', 558)):
    s, h, b = net.fetch(f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={i}&documentType=-1&fromDate=20090101&toDate=20261225&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=9000&lang=E', net.DATA / f'list_{n}.json')
    print(n, s, len(b))
# the Chinese-language list, for the Shanghai half-year and yearly reports (Chinese accounting rules), which come out the same evening
s, h, b = net.fetch('https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId=9217&documentType=-1&fromDate=20130801&toDate=20261225&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=9000&lang=ZH', net.DATA / 'list_parent_zh.json')
print('parent, Chinese', s, len(b))
