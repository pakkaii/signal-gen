"""Saves the report list pages of www.bonava.com (pages the site itself links to). Stops at the first refusal."""
import sys, pathlib
from net import fetch, DATA
B = "https://www.bonava.com/en/investors/reports-and-presentations"
for p in [0, 1, 2, 3, 5, 6, 7, 8]:
    s, h, b = fetch(B + (f"?page={p}" if p else ""), DATA / f"list_{p}.html")
    print(p, s, len(b))
    if s != 200:
        sys.exit("STOP")
