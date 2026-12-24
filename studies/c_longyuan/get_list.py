"""HKEXnews title list for China Longyuan (owner-reported permission of 21 Dec 2026)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
s, h, b = net.fetch('https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId=41318&documentType=-1&fromDate=20091101&toDate=20261224&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', net.DATA / 'list.json')
print(s, len(b))
