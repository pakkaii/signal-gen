"""The older end of GSK's results list (pages 8 to 10), run after get_gsk.py has finished."""
import json, re, sys
from net import fetch, DATA
W = json.loads((DATA / "gsk_links.json").read_text())
def go(u, d):
    s, h, b = fetch(u, DATA / d); print(d, s, len(b), flush=True)
    if s != 200: sys.exit("stopped: refusal")
    return b
for p in (8, 9, 10):
    for m in re.finditer(r'/media/[a-z0-9]+/([^"\'>\s]*)\.pdf', go(f"https://www.gsk.com/en-gb/investors/quarterly-results/?p={p}&ps=10", f"gsk_list_{p}.html").decode("utf-8", "replace")): W.setdefault(m[1], "https://www.gsk.com" + m[0])
(DATA / "gsk_links.json").write_text(json.dumps(W, indent=1))
for n, u in sorted(W.items()):
    if n == "q1-2022-announcement" or re.search(r"(q[1-4]|fy)-20(18|19)-results-announcement", n): go(u, "gsk_" + n + ".pdf")
