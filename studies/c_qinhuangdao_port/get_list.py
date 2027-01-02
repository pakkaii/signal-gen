"""HKEXnews title list for Qinhuangdao Port, 3369 (permission reported by the owner, 21 Dec 2026), 10 s apart, stop at any refusal. Titles and dates only."""
import re, sys
import net
s, h, b = net.fetch('https://www1.hkexnews.hk/search/prefix.do?&callback=callback&lang=EN&type=A&name=03369&market=SEHK', net.DATA / 'prefix.txt')
if s != 200: sys.exit(f'stopped {s}')
i = re.search(r'"stockId":(\d+),"code":"03369"', b.decode('utf-8', 'replace'))[1]
s, h, b = net.fetch(f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={i}&documentType=-1&fromDate=20131001&toDate=20261130&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', net.DATA / 'list.json')
print(i, s, len(b))
