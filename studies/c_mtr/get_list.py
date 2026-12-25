"""HKEXnews title list for MTR Corporation (00066; owner-reported permission of 21 Dec 2026)."""
import re, net
s, h, b = net.fetch('https://www1.hkexnews.hk/search/prefix.do?callback=callback&lang=EN&type=A&name=00066&market=SEHK', net.DATA / 'prefix.txt')
print(s, b[:300]); i = re.search(rb'"stockId":(\d+)', b)[1].decode()
s, h, b = net.fetch(f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={i}&documentType=-1&fromDate=20090101&toDate=20261225&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', net.DATA / 'list.json')
print(s, len(b))
