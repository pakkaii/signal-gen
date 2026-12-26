"""HKEXnews documents of 0062 (owner-reported permission, 21 Dec 2026). get_docs.py KIND [REGEX on date]; writes documents.csv. KIND: results | notices"""
import csv, html, json, re, sys, net
net.DEFAULT_GAP = 10
R = []
for x in json.loads(json.load(open(net.DATA / "list.json", encoding="utf-8"))["result"]):
    t = html.unescape(re.sub(r"\s+", " ", x["TITLE"])).strip(); d = x["DATE_TIME"]; l = x["FILE_LINK"]; iso = f"{d[6:10]}-{d[3:5]}-{d[:2]}"
    if not l.endswith(".pdf"): continue
    k = "results" if re.search(r"(?i)Announcement of interim results|Final Results Announcement", t) else "notices" if re.search(r"(?i)^(supplemental |clarification )?announcement$|profit warning|business update", t) else None
    if k: R.append([k, iso, d[11:], t, "https://www1.hkexnews.hk" + l, f"{k}/{iso.replace('-', '')}.pdf"])
R.sort()
with open("documents.csv", "w", newline="", encoding="utf-8") as h: w = csv.writer(h); w.writerow(["kind", "date", "time_hkt", "title", "link", "file"]); w.writerows(R)
for r in R:
    if r[0] != sys.argv[1] or (len(sys.argv) > 2 and not re.search(sys.argv[2], r[1])): continue
    s, h, b = net.fetch(r[4], net.DATA / r[5]); print(r[1], r[3][:60], s, len(b), flush=True)
    if s != 200: break
