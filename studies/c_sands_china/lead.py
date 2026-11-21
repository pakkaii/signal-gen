"""Lead check: does Las Vegas Sands publish anything between earnings releases that gives away
Sands China's quarterly revenue before the quarter's market total is known?

Reads every 8-K downloaded by get_data.py (data/8k, data/filings.json), groups them by item
number, and scans the ones that are not earnings releases (item 2.02) for quarter-to-date or
preliminary figures, and for hold (luck) comments.
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textutil import to_text  # noqa: E402

DATA = os.path.join(HERE, "data")
filings = json.load(open(os.path.join(DATA, "filings.json")))
ITEMS = {"2.02": "results", "7.01": "Reg FD disclosure", "8.01": "other events", "5.02": "officers",
         "5.07": "shareholder vote", "1.01": "material agreement", "2.03": "debt", "9.01": "exhibits",
         "5.03": "bylaws", "2.05": "exit costs", "2.06": "impairment", "1.02": "end of agreement", "3.03": "rights"}
c = collections.Counter()
for fl in filings:
    for it in (fl["items"] or "").split(","):
        if it:
            c[it] += 1
print(f"{len(filings)} 8-Ks, {filings[0]['date']} to {filings[-1]['date']}; by item:")
for it, n in sorted(c.items()):
    print(f"  {it} {ITEMS.get(it, '')}: {n}")

PAT = re.compile(r"net revenues totaled|quarter[- ]to[- ]date|preliminary|month[- ]to[- ]date|so far (?:this|in the) quarter|"
                 r"(?:estimate|expect)s? (?:that )?(?:its |our )?(?:net revenue|revenue|adjusted property ebitda|ebitda)|"
                 r"hold[- ](?:adjusted|normalized)|win percentage|gross gaming revenue|ggr", re.I)
import csv
release_urls = {r["url"].rsplit("/", 1)[0] + "/" for r in csv.DictReader(open(os.path.join(HERE, "reported_wide.csv")))}
non_results = [fl for fl in filings if fl["base"] not in release_urls]
print(f"\nNon-earnings 8-Ks scanned (every 8-K other than the {len(release_urls)} quarterly releases used): {len(non_results)}")
hits = 0
for fl in non_results:
    acc = fl["acc"].replace("-", "")
    found = []
    for d in fl["docs"]:
        p = os.path.join(DATA, "8k", f"{fl['date']}_{acc}_{d}")
        if not os.path.exists(p):
            continue
        t = re.sub(r"\s+", " ", to_text(p))
        for m in PAT.finditer(t):
            found.append(t[max(0, m.start() - 150):m.end() + 200])
    if found:
        hits += 1
        print(f"\n--- {fl['date']} items {fl['items']} {fl['base']}  ({len(found)} hits)")
        for s in found[:4]:
            print("   ...", s, "...")
print(f"\nNon-earnings 8-Ks with any hit: {hits}")

# the disclosures that matter: Sands China's own revenue for part of a quarter, before the release
print("\n=== 8-Ks giving Sands China net revenue for months of a quarter not yet reported ===")
for fl in non_results:
    acc = fl["acc"].replace("-", "")
    for d in fl["docs"]:
        p = os.path.join(DATA, "8k", f"{fl['date']}_{acc}_{d}")
        t = re.sub(r"\s+", " ", to_text(p)) if os.path.exists(p) else ""
        for m in re.finditer(r"SCL(?:'s)? net revenues totaled[^.]*\.(?:[^.]*\.)?", t):
            print(f"  {fl['date']} {fl['base']}: {m.group(0)[:300]}")
