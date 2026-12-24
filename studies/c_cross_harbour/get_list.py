"""HKEXnews title list for The Cross-Harbour (Holdings), 0032 (owner-reported permission of 21 Dec 2026), 10 s apart, stop at any refusal."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
s, h, b = net.fetch('https://www1.hkexnews.hk/search/prefix.do?callback=callback&lang=EN&type=A&name=00032&market=SEHK', net.DATA / 'prefix.txt')
if s != 200: sys.exit(f'stopped {s}')
m = re.search(r'"stockId":(\d+),"code":"00032"', b.decode('utf-8', 'replace')); print(b[:200]); i = m[1]
s, h, b = net.fetch(f'https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={i}&documentType=-1&fromDate=20070101&toDate=20261224&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E', net.DATA / 'list.json')
print(i, s, len(b))
