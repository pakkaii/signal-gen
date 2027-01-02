"""2 January 2027, for the live rule only: MMG's list of notices since 1 July 2026 and the notices on the nickel purchase.
hkexnews.hk by script under the written permission the project owner reported on 21 December 2026; 10 s apart; stops at the first answer other than 200."""
import json, re, subprocess, sys
import net
sys.stdout.reconfigure(encoding="utf-8"); D = net.DATA / "live"; SITE = "https://www1.hkexnews.hk"
def get(u, p):
    s, h, b = net.fetch(u, p)
    if s != 200: sys.exit(f"answered {s}: stop, no retry")
    return b
i = sys.argv[1]
L = json.loads(json.loads(get(f"{SITE}/search/titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={i}&documentType=-1&fromDate=20260701&toDate=20270102&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=6000&lang=E", D / "list_setup.json").decode("utf-8"))["result"])
for x in L: print(x["STOCK_CODE"], x["DATE_TIME"], re.sub(r"\s+", " ", x["TITLE"])[:110])
for x in L:
    if re.search("NICKEL", x["TITLE"], re.I) and x["DATE_TIME"][3:5] in ("11", "12", "01"):
        p = D / (x["FILE_LINK"].rsplit("/", 1)[1]); get(SITE + x["FILE_LINK"], p); subprocess.run(["pdftotext", "-layout", str(p), str(p.with_suffix(".txt"))]); print("saved", p.name)
