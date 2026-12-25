"""Downloads Yamato's monthly parcel-count notices (one page per month) listed on its monthly archive page.
Stops at the first refusal. Files stay local (data/ is git-ignored)."""
import re, sys
from net import fetch, DATA
t = open(DATA / "site/monthly.html", encoding="utf-8").read()
first = int(sys.argv[1]) if len(sys.argv) > 1 else 2014
for block in re.split(r"(?=\d{4}年3月期（)", t)[1:]:
    fy = int(block[:4])
    if fy < first: break
    for href, m in re.findall(r'href="([^"]+)"[^>]*>\s*(\d+)月度', block):
        m = int(m); y = fy if m <= 3 else fy - 1
        dest = DATA / f"counts/{y}-{m:02d}{'.pdf' if href.endswith('pdf') else '.html'}"
        s, h, b = fetch("https://www.yamato-hd.co.jp" + href if href.startswith("/") else href, dest)
        print(y, m, href, s, len(b), flush=True)
        if s in (401, 403, 418, 429) or not isinstance(s, int): sys.exit("STOP: refusal or error")
