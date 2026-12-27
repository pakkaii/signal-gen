"""Chinese-section title lists of China Galaxy on hkexnews.hk (owner-reported permission, 21 December 2026)."""
from net import fetch, DATA
for a, b in (("20170101", "20200430"), ("20220801", "20261227")):
    u = ("https://www1.hkexnews.hk/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK"
         "&documentType=-1&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=3000&stockId=87849"
         f"&fromDate={a}&toDate={b}&title=&lang=ZH")
    s, h, body = fetch(u, DATA / f"zh_{a}.json")
    print(a, b, s, len(body))
    if s != 200:
        raise SystemExit("stopped")
