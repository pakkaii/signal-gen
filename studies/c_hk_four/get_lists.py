"""HKEXnews title lists for the three companies (owner-reported permission of 21 Dec 2026), 10 s apart, stop at any refusal."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
for c, i in dict(geely=312, cathay=517, sunny=15785, airchina=8366, eastern=1558).items():
    s, h, b = net.fetch(f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={i}&documentType=-1&fromDate=20070101&toDate=20261223&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', net.DATA / f'list_{c}.json')
    print(c, s, len(b), flush=True)
    if s != 200: sys.exit('stopped')
