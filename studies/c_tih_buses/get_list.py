"""HKEXnews title list for Transport International Holdings (00062; owner-reported permission of 21 Dec 2026)."""
import re, sys, net
net.DEFAULT_GAP = 10
s, h, b = net.fetch("https://www1.hkexnews.hk/robots.txt"); print("robots", s)
if s not in (200, 404): sys.exit("stopped")
s, h, b = net.fetch('https://www1.hkexnews.hk/search/prefix.do?callback=callback&lang=EN&type=A&name=00062&market=SEHK', net.DATA / 'prefix.txt')
print(s, b[:300]); i = re.search(rb'"stockId":(\d+)', b)[1].decode()
s, h, b = net.fetch(f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={i}&documentType=-1&fromDate=20090101&toDate=20261226&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', net.DATA / 'list.json')
print(s, len(b))
