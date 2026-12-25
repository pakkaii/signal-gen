"""HKEXnews title list for China Merchants Port (00144, stock id 248; owner-reported permission of 21 Dec 2026). One request."""
import net
s, h, b = net.fetch('https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId=248&documentType=-1&fromDate=20090101&toDate=20261225&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', net.DATA / 'list.json')
print(s, len(b))
