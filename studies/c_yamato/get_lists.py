"""Downloads the yearly back-number index pages (titles and links only, no figures)."""
import re, sys
from net import fetch, DATA
for u in ("briefing", "results"):
    t = open(DATA / f"site/bn_{u}.html", encoding="utf-8").read()
    for h in dict.fromkeys(re.findall(rf'href="(/investors/library/{u}/(?:20\d\d|h\d\d)\.html)"', t)):
        s, _, b = fetch("https://www.yamato-hd.co.jp" + h, DATA / f"site/{u}_{h.split('/')[-1]}")
        print(h, s, flush=True)
        if s in (401, 403, 418, 429) or not isinstance(s, int): sys.exit("STOP")
