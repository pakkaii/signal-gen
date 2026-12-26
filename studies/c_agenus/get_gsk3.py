"""Extra: the April to June 2018 release and three call transcripts, only to look for a yearly outlook for Shingrix."""
import json, sys
from net import fetch, DATA
W = json.loads((DATA / "gsk_links.json").read_text())
for n in ("q2-2018-results-and-rd-update-announcement", "fy-2018-results-transcript", "q1-2019-results-transcript", "q2-2019-results-transcript"):
    if n not in W: print("not listed", n); continue
    s, h, b = fetch(W[n], DATA / f"gsk_{n}.pdf"); print(n, s, len(b))
    if s != 200: sys.exit("stopped")
