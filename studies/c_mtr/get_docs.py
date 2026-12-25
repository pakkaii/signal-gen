"""Downloads MTR's results announcements and reports from HKEXnews (owner-reported permission of 21 Dec 2026). RUN ONLY AFTER frozen_choices.json AND score.py ARE COMMITTED.
Usage: get_docs.py results | reports PATTERN (dates, big files).  Writes documents.csv."""
import csv, html, json, re, sys, net
R = []
for x in json.loads(json.load(open(net.DATA / "list.json", encoding="utf-8"))["result"]):
    t = html.unescape(re.sub(r"\s+", " ", x["TITLE"])).strip(); d = x["DATE_TIME"]; l = x["FILE_LINK"]
    if not l.endswith(".pdf") or re.search("letter|poll|^[^A].*dividend", t, re.I): continue
    k = "results" if re.match(r"Announcement of (Una|A)udited Results", t) else "reports" if re.match(r"(Interim|Annual) Report 20\d\d$", t) else None
    iso = f"{d[6:10]}-{d[3:5]}-{d[:2]}"
    if k and iso > "2010": R.append([k, iso, d[11:], t, "https://www1.hkexnews.hk" + l, f"{k}/{iso.replace('-', '')}.pdf"])
R.sort()
with open("documents.csv", "w", newline="", encoding="utf-8") as h: w = csv.writer(h); w.writerow(["kind", "date", "time_hkt", "title", "link", "file"]); w.writerows(R)
for r in R:
    if (sys.argv[1] == "reports" and len(sys.argv) < 3) or r[0] != sys.argv[1] or (len(sys.argv) > 2 and not re.search(sys.argv[2], r[1])): continue
    s, h, b = net.fetch(r[4], net.DATA / r[5]); print(r[1], r[3][:60], s, len(b), flush=True)
    if s in (401, 403, 429): break
