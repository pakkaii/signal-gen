"""List the PDF files the company's own open file index shows for a date window (names only)."""
import json, sys
from net import fetch, DATA
a, b, tag = sys.argv[1:4]
for p in range(1, 8):
    s, h, body = fetch(f"https://www.quinenco.cl/wp-json/wp/v2/media?per_page=100&page={p}&after={a}T00:00:00&before={b}T00:00:00", DATA / f"web/media_{tag}_{p}.json")
    if s != 200:
        print("status", s); break
    d = json.loads(body)
    for x in d:
        if x["source_url"].lower().endswith(".pdf"):
            print(x["date"][:10], x["source_url"].split("uploads/")[1])
    if len(d) < 60: break   # some entries are hidden, so a full page can be shorter than 100
