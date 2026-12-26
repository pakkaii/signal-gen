"""Downloads the 120 monthly output notices named in notices.csv, 10 seconds apart; stops at the first refusal."""
import csv
from net import fetch, DATA, HERE
print("portfolio", fetch("https://www.ichigo-green.co.jp/portfolio/", DATA / "portfolio.html")[0], flush=True)
for r in csv.DictReader(open(HERE / "notices.csv", encoding="utf-8")):
    if r["month"].startswith("?") and "theft" not in r["month"] and "桐生" not in r["month"]: continue
    s, h, b = fetch("https://www.ichigo-green.co.jp" + r["link"], DATA / "pdf" / (r["date_in_file_name"] + ("" if r["month"][0] != "?" else "_other") + ".pdf"))
    print(r["month"][:7], s, len(b), flush=True)
    if s in (401, 403, 429, 503) or not isinstance(s, int): break
