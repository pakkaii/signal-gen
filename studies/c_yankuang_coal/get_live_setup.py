"""2 January 2027, for the live rule only: the company's list of notices since 1 December 2026 and its notices on mines bought in 2026.
hkexnews.hk by script under the written permission the project owner reported on 21 December 2026; 10 s apart; stops at the first answer other than 200."""
import html, json, re, sys
import net, read_docs as rd
D = net.DATA / "live"; SITE = "https://www1.hkexnews.hk"
def get(u, p):
    s, h, b = net.fetch(u, p)
    if s != 200: sys.exit(f"answered {s}: stop, no retry")
    return b
L = json.loads(json.loads(get(f"{SITE}/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId=2616&documentType=-1&fromDate=20261201&toDate=20270102&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E", D / "list_setup.json").decode("utf-8"))["result"])
for x in L: print(x["STOCK_CODE"], x["DATE_TIME"], " ".join(html.unescape(re.sub("<.*?>", " ", x["TITLE"])).split())[:150])
for u in ("2026/1001/2026100100007.pdf", "2026/1117/2026111701084.pdf", "2026/0603/2026060300540.pdf"):
    p = D / u.rsplit("/", 1)[1]; get(f"{SITE}/listedco/listconews/sehk/{u}", p); print("saved", p.name, len(rd.text(p).split("\n")), "lines")
