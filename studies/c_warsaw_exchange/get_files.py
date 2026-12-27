"""Downloads the 39 quarter-end monthly trading files (www.gpw.pl). Can be stopped and started again.
Stops for good at the first refusal. A transfer that breaks off is tried again at most twice."""
import csv
import re
import sys
import time

from net import DATA, HERE, fetch

page = (DATA / "gpw_mies.html").read_text(encoding="utf-8", errors="replace")
links = {}
for u in re.findall(r'href="([^"]*Grupa_GPW_obroty[_-](?:03|06|09|12)_20\d\d\.xlsx)"', page):
    m, y = re.search(r"(\d\d)_(20\d\d)\.xlsx", u).groups()
    links[f"{y}Q{int(m) // 3}"] = "https://www.gpw.pl/" + u.replace("https://www.gpw.pl", "").lstrip("/")
print(len(links), "files on the list", flush=True)
dates = HERE / "file_dates.csv"
if not dates.exists():
    dates.write_text("quarter,server_date\n", encoding="utf-8")
for q in sorted(links):
    dest = DATA / "files" / f"{q}.xlsx"
    if dest.exists():
        continue
    for attempt in range(3):
        s, h, b = fetch(links[q], dest)
        if s == 200:
            break
        if isinstance(s, int):
            sys.exit(f"STOP: {q} answered {s}")
        time.sleep(30)
    else:
        print(q, "broke off three times", flush=True)
        continue
    if b[:2] != b"PK":
        dest.unlink()
        if b"<title>G\xc5\x82\xc3\xb3wny Rynek GPW - 404</title>" in b:      # dead link on the exchange's own list, not a refusal
            print(q, "404: page not found", flush=True)
            continue
        sys.exit(f"STOP: {q} is not a spreadsheet")
    with open(dates, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([q, h.get("Last-Modified", "")])
    print(q, len(b), h.get("Last-Modified"), flush=True)
s, h, b = fetch("https://www.gpw.pl/pub/GPW/files/XLS/RI/dane/Grupa_GPW_obroty_04_2024.xlsx", DATA / "extra" / "2024-04.xlsx")
print("April 2024 (stands in for the dead March 2024 link)", s, len(b), h.get("Last-Modified"))
print("done")
