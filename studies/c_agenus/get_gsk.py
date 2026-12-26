"""GSK's results releases from its own results list (www.gsk.com), one at a time, 10 s apart. Stops at any refusal."""
import re, sys
from net import fetch, DATA
W = {}
def add(t):
    for m in re.finditer(r'/media/[a-z0-9]+/([^"\'>\s]*)\.pdf', t): W.setdefault(m[1], "https://www.gsk.com" + m[0])
def go(u, d):
    s, h, b = fetch(u, DATA / d); print(d, s, len(b), flush=True)
    if s != 200: sys.exit("stopped: refusal")
    return b
for p in range(1, 8): add(go(f"https://www.gsk.com/en-gb/investors/quarterly-results/?p={p}&ps=10", f"gsk_list_{p}.html").decode("utf-8", "replace"))
import json; (DATA / "gsk_links.json").write_text(json.dumps(W, indent=1))
for n, u in sorted(W.items()):
    if re.search(r"results-announcement|results-2023-a4", n) and re.search(r"20(18|19|2\d)", n): go(u, "gsk_" + n + ".pdf")
