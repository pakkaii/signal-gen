"""notices.py: lists Toho's monthly notices (dates and links only) from the site's own yearly news lists -> notices.csv"""
import csv, json, re, sys, unicodedata
from net import fetch, DATA, HERE
rows, odd = [], []
for y in range(2013, 2027):
    s, h, b = fetch(f"https://www.toho.co.jp/ir/news/json/{y}.json", DATA / "news" / f"{y}.json")
    if s != 200: sys.exit(f"STOP {s} {y}")
    for r in json.loads(b.decode("utf-8")):
        t = unicodedata.normalize("NFKC", r["title"])
        if not re.search("興行|興収|営業部門|配給部門", t): continue
        m = re.search(r"(\d{4})年\s*(\d{1,2})月", t)
        kind = "distribution" if "営業" in t or "配給" in t else "cinemas" if "映画興行" in t else "?"
        if m: rows.append([f"{m[1]}-{int(m[2]):02d}", kind, r["date"][:10], r["url"], re.sub(r"\d{3,}(?!年)", "#", t)])
        else: odd.append((r["date"], re.sub(r"\d", "#", t)))
rows.sort()
csv.writer(open(HERE / "notices.csv", "w", newline="", encoding="utf-8")).writerows([["month", "kind", "notice_date", "url", "title"]] + rows)
print(len(rows)); print(odd)
