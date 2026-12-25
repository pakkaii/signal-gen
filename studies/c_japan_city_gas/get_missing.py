"""Download the figure tables not yet saved, and the October 2026 correction note; one at a time, 10 s apart."""
import csv, sys
from net import fetch, DATA
for r in csv.DictReader(open("doclist.csv", encoding="utf-8")):
    want = r["kind"] == "detail" or r["url"].endswith("20261029_6.pdf")
    if want and not (DATA / r["saved"]).exists():
        s, _, b = fetch(r["url"], DATA / r["saved"])
        print(r["saved"], s, len(b), flush=True)
        if s in (401, 403, 429): sys.exit("refused, stop")
