"""Lokum's group revenue, read from the 'selected figures' table of each report page (running totals, thousands of zloty).
Writes data/rev_ytd_lokum.csv: year, quarters covered, revenue, printed, own or comparative."""
import csv, glob, re, sys
from text import plain
out = {}
for p in sorted(glob.glob("data/periodic_lk/*.html")):
    n = p.replace("\\", "/").split("/")[-1]; d = n[:10]
    if re.search(r"raport-(okresowy-)?roczny", n) and "skons" not in n: continue   # stand-alone company, not the group
    t = re.sub(r"\n+", " | ", plain(p)); t = t[t.find("Treść raportu"):]
    m = re.search(r"Przychody ze sprzeda\w*\s*\|\s*([\d ]+)(?:,00)?\s*\|\s*([\d ]+)(?:,00)?\s*\|", t)
    if not m: print("no table", n); continue
    a, b = (int(x.replace(" ", "")) for x in m.groups())
    mo = int(d[5:7]); k = {3: 4, 5: 1, 8: 2, 9: 2, 11: 3}[mo]; y = int(d[:4]) - (k == 4)
    out.setdefault((y, k), []).append((d, a / 1000, "own")); out.setdefault((y - 1, k), []).append((d, b / 1000, "comparative"))
with open("data/rev_ytd_lokum.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("company,year,quarters,ytd,printed,kind".split(","))
    for (y, k), v in sorted(out.items()):
        for d, a, kind in v: w.writerow(["lokum", y, k, a, d, kind])
        own = [x for x in v if x[2] == "own"]; com = [x for x in v if x[2] != "own"]
        print(y, k, [x[1] for x in own], [x[1] for x in com], "CHANGED LATER" if own and com and own[0][1] != com[0][1] else "")
