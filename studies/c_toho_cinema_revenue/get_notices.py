"""get_notices.py: saves every monthly cinema notice listed in notices.csv (December 2012 on). Can be stopped and started again; stops for good at the first refusal."""
import csv, sys
from net import fetch, DATA, HERE
for r in csv.DictReader(open(HERE / "notices.csv", encoding="utf-8")):
    if r["kind"] != "cinemas": continue
    u = r["url"] if r["url"].startswith("http") else "https://www.toho.co.jp" + r["url"]
    s, h, b = fetch(u, DATA / "cinemas" / f"{r['month']}_{r['notice_date']}.pdf")
    if s != 200: sys.exit(f"STOP {s} {u}")
print("DONE cinemas")
