"""get_papers.py KIND FY-Q ... | KIND all: saves Toho's results papers named in papers.csv. Stops for good at the first refusal."""
import csv, sys
from net import fetch, DATA, HERE
kind, want = sys.argv[1], sys.argv[2:]
for r in csv.DictReader(open(HERE / "papers.csv", encoding="utf-8")):
    n = f"{r['fy_end_feb']}-{r['quarter']}"
    if r["kind"] != kind or not (want == ["all"] or n in want): continue
    u = r["url"] if r["url"].startswith("http") else "https://www.toho.co.jp" + r["url"]
    s, h, b = fetch(u, DATA / kind / f"{n}.pdf")
    if s != 200: sys.exit(f"STOP {s} {u}")
print("DONE", kind)
