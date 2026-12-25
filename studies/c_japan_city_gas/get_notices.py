"""Downloads the Ministry of Finance's dated notices of the provisional trade figures for the last two months of each
quarter-end (their first line gives the print date), 10 s apart."""
import sys
from net import fetch, DATA
B = "https://www.customs.go.jp/toukei/shinbun/trade-st/"
for y in range(2011, 2027):
    for m in (3, 6, 9, 12):
        if (y, m) > (2026, 9) or (y, m) < (2011, 6): continue
        s, _, b = fetch(f"{B}gaiyo{y}_{m:02d}.pdf", DATA / f"cus/gaiyo{y}_{m:02d}.pdf")
        print(y, m, s, len(b), flush=True)
        if s in (401, 403, 429): sys.exit("refused")
for f in ("2026/2026115.xml", "2026/2026106.xml", "2026/2026121.xml"):
    s, _, b = fetch(B + f, DATA / ("cus/" + f.split("/")[1])); print(f, s, len(b), flush=True)
