"""Download the list (titles and timestamps only) of every Paradox press release from the
company's own site. 100 per request, 6 seconds apart, one process only.
Writes data/paradox/press_list.json
"""
import json, os, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "paradox", "press_list.json")
UA = {"User-Agent": "research-script/1.0"}
items, i = [], 0
while True:
    u = f"https://www.paradoxinteractive.com/api/cision/articles?type=press-releases&pageIndex={i}&pageSize=100&language=en"
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
        d = json.loads(r.read())
    items += d["items"]
    print(i, len(d["items"]), d.get("total"), d.get("isComplete"), flush=True)
    if d.get("isComplete") or not d["items"] or i > 60:
        break
    i += 1
    time.sleep(6)
json.dump(items, open(OUT, "w", encoding="utf8"), ensure_ascii=False, indent=0)
print("saved", len(items))
