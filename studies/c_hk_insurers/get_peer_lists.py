"""Title lists of five large insurers on the Hong Kong exchange's site (permission reported by the owner, 21 December 2026), for the rivals."""
import json, re, sys
import net
net.DEFAULT_GAP = 10.5
B = "https://www1.hkexnews.hk/search/"
for code in ("02628", "02601", "01336", "02318", "01339"):
    s, h, b = net.fetch(B + f"prefix.do?callback=callback&lang=EN&type=A&name={code}&market=SEHK", net.DATA / "lists" / f"p{code}.txt")
    if s != 200: print("STOP", s); sys.exit(1)
    m = [x for x in json.loads(re.search(rb"\((.*)\)", b, re.S)[1])["stockInfo"] if x["code"] == code]
    print(code, m[0]["stockId"], m[0]["name"], flush=True)
    s, h, b = net.fetch(B + f"titleSearchServlet.do?sortDir=0&sortByOptions=DateTime&category=0&market=SEHK&stockId={m[0]['stockId']}&documentType=-1&fromDate=20160101&toDate=20261228&title=&searchType=0&t1code=-2&t2Gcode=-2&t2code=-2&rowRange=3000&lang=E", net.DATA / "lists" / f"l{code}.json")
    if s != 200: print("STOP", s); sys.exit(1)
    print(len(json.loads(json.loads(b)["result"])), flush=True)
