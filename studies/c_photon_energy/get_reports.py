"""Downloads every monthly report on the company's own list (permission reported by the owner, 26 December 2026).
10 seconds apart, one at a time. Stops at the first refusal. Files stay in data/ (never committed)."""
import csv, re, sys
from net import fetch, DATA
M = "january february march april may june july august september october november december".split()
for r in csv.DictReader(open(DATA / "list.csv", encoding="utf8")):
    w = r["title"].lower().split()
    ym = f"{int(w[-1])}-{M.index(w[-2]) + 1:02d}"
    s, h, b = fetch("https://ir.photonenergy.com" + r["href"], DATA / f"pdf/{ym}.pdf")
    if s != 200:
        print(ym, s, flush=True)
        if s != 404:
            print("STOP: refused or failed"); sys.exit(1)
    elif b[:4] != b"%PDF":
        print(ym, "not a PDF", b[:200], flush=True); sys.exit(1)
print("done")
