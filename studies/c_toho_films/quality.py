"""quality.py: checks on the weekly tables, amounts never shown: pages per week, films per page, printed yen, odd values"""
import csv, datetime as dt, math, sys, pathlib
from collections import defaultdict, Counter
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
G = defaultdict(dict)
for r in csv.DictReader(open(H / "data" / "weeks.csv", encoding="utf-8")): G[(r["posted"], r["page"], r["week_end"])][int(r["rank"])] = r
tt = {r["title"]: r["toho"] == "1" for r in csv.DictReader(open(H / "data" / "titles.csv", encoding="utf-8"))}
prev, seen, noyen, C, nopage = None, {}, [], Counter(), []
for (posted, page, end), f in sorted(G.items()):
    p = dt.date.fromisoformat(posted); sun = dt.date.fromisoformat(end); msg = []
    if sun in seen: msg.append(f"second page for {sun} (first {seen[sun]})")
    if prev and (sun - prev).days > 7 and (sun - prev).days < 60: msg.append(f"gap after {prev}: {(sun-prev).days//7-1} week(s)")
    seen[sun] = page; prev = sun
    if (p - sun).days > 4: msg.append(f"posted {(p - sun).days} days after its Sunday {sun}")
    if len(f) != 10: msg.append(f"{len(f)} films")
    y = [(k, float(f[k]["we"])) for k in sorted(f) if f[k]["we"]]
    if not y: noyen.append(page); msg.append("NO YEN")
    for (i, u), (j, v) in zip(y, y[1:]):
        if v > u * 1.25: msg.append(f"rank {j} above rank {i} by factor {v/u:.1f}")
        if u / v > 12: msg.append(f"rank {i} is {u/v:.0f} times rank {j}")
    for k in f:
        if f[k]["we"] and f[k]["tot"] and float(f[k]["we"]) > float(f[k]["tot"]) * 1.001: msg.append(f"rank {k}: weekend above total")
        era = "2015-19" if posted < "2020-01-20" else "2023-26"
        if tt.get(f[k]["title"]): C[era, "yen" if f[k]["we"] else "total only" if f[k]["tot"] else "rank only"] += 1
    if 1 not in f or not f[1]["we"]: msg.append("no yen at rank 1")
    if msg: print(page, "; ".join(msg))
print("pages", len(G), "without any yen", len(noyen), C)
print("printed yen per page", sorted(Counter(sum(1 for r in f.values() if r["we"]) for f in G.values()).items()))
