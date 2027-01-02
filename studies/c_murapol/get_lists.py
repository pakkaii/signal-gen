"""biznesradar.pl news list of Murapol, page by page, through the shared lock (10 s). Any answer other than 200 ends it."""
import re, sys, time
from net import fetch, DATA
def get(i):
    s, h, b = fetch(f"https://www.biznesradar.pl/wiadomosci/MUR,{i}", DATA / f"lists/MUR_{i}.html")
    if s != 200: print("STOP", s, i); sys.exit(1)
    time.sleep(1.5)
    return b.decode("utf8", "replace")
n = max([int(x) for x in re.findall(r"/wiadomosci/[^\",/]+,(\d+)", get(1))] + [1]); print("pages", n, flush=True)
for i in range(2, n + 1): get(i)
print("done")
