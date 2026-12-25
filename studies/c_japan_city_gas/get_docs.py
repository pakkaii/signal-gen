"""get_docs.py KIND...: download the listed Osaka Gas documents of these kinds, one at a time, 10 s apart."""
import csv, sys
from net import fetch, DATA
for k in sys.argv[1:]:
    for r in csv.DictReader(open("doclist.csv", encoding="utf-8")):
        if r["kind"] == k:
            s, _, b = fetch(r["url"], DATA / r["saved"])
            print(r["saved"], s, len(b), flush=True)
            if s in (401, 403, 429): sys.exit("refused, stop")
