"""One more rival document: PICC Group's nine months 2018, whose title the rule of get_peers.py misses."""
import json
import net
net.DEFAULT_GAP = 10.5
x = [x for x in json.loads(json.load(open(net.DATA / "lists" / "l01339.json", encoding="utf8"))["result"]) if x["DATE_TIME"].startswith("30/10/2018") and "NINE MONTHS" in x["TITLE"]]
print(len(x)); s, h, b = net.fetch("https://www1.hkexnews.hk" + x[0]["FILE_LINK"], net.DATA / "peers" / "01339_20181030.pdf"); print(s, len(b))
