"""stamps.py: results days. Asks the exchange only for the time stamp of each report file in its own list (HEAD, nothing copied)."""
import csv, re, sys
from net import fetch, DATA
t = open(DATA / "nbreports.html", encoding="utf-8").read()
f = sorted(set(re.findall(r'"(/market/upload/reports/tsm/((?:2018|2019|202[3-6])_q[1-4])_en(?:_eur)?_con(?:_00)?\.pdf)"', t)))
with open("stamps.csv", "w", newline="") as h:
    w = csv.writer(h); w.writerow(["quarter", "exchange_file_stamp_utc", "status"])
    for u, q in f:
        s, hd, _ = fetch("https://www.nasdaqbaltic.com" + u, head=True)
        lm = next((v for k, v in hd.items() if k.lower() == "last-modified"), "")
        w.writerow([q.replace("_q", "Q"), lm, s]); print(q, s, lm, flush=True)
        if s in (401, 403, 429, 503): sys.exit("refused")
