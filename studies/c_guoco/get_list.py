"""HKEXnews title list for Guoco Group (00053, stock id 83; permission reported by the owner on 21 December 2026, not seen by us). One request."""
import net
s, h, b = net.fetch('https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId=83&documentType=-1&fromDate=20080101&toDate=20261226&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', net.DATA / 'list.json')
print(s, len(b))
