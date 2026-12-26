"""get_notices.py KIND MONTH ... : saves Toho's own notices (PDF) for the given kind (distribution|cinemas); 'all' = every month"""
import csv, sys
from net import fetch, DATA, HERE
kind, want = sys.argv[1], sys.argv[2:]
for r in csv.DictReader(open(HERE / "notices.csv", encoding="utf-8")):
    if r["kind"] != kind or not (want == ["all"] or r["month"] in want or r["month"][:4] in want): continue
    u = r["url"] if r["url"].startswith("http") else "https://www.toho.co.jp" + r["url"]
    s, h, b = fetch(u, DATA / kind / f"{r['month']}_{r['notice_date']}.pdf")
    if s != 200: sys.exit(f"STOP {s} {u}")
print("DONE", kind)
