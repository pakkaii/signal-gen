"""prints the text of a saved terms page (json from the site's own page system)"""
import json, gzip, sys
b = open(sys.argv[1], "rb").read()
if b[:2] == b"\x1f\x8b": b = gzip.decompress(b)
j = json.loads(b); print("entries:", j.get("total"), [i["fields"].get("url") for i in j["items"]])
def w(n):
    if isinstance(n, dict):
        if n.get("nodeType") == "text": print(n["value"])
        for v in n.values(): w(v)
    elif isinstance(n, list):
        for v in n: w(v)
w(j)
