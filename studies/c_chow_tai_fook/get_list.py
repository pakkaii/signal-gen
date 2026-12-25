"""HKEXnews title list for Chow Tai Fook (01929, stock id 69691; owner-reported permission of 21 Dec 2026). One request."""
import net
s, h, b = net.fetch('https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId=69691&documentType=-1&fromDate=20100801&toDate=20261225&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', net.DATA / 'list_ctf.json')
print(s, len(b))
