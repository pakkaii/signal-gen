"""strefainwestorow.pl (terms read earlier: no ban on scripts, no public spreading; pages stay in data/). get_si.py list N | get_si.py URL [URL ...]"""
import hashlib, re, sys, time
from net import fetch, DATA
def get(u, f):
    s, h, b = fetch(u, DATA / "si" / f); print(s, len(b), f, flush=True)
    if s != 200: sys.exit("STOP")
    time.sleep(1.5)
if sys.argv[1] == "list":
    for i in range(int(sys.argv[2]), int(sys.argv[3]) + 1): get("https://strefainwestorow.pl/notowania/spolki/PLMURPL00190" + (f"?page={i}" if i else ""), f"list_{i}.html")
else:
    for u in sys.argv[1:]: get(u, re.search(r"/wiadomosci/(\d{8})/", u)[1] + "_" + hashlib.sha256(u.encode()).hexdigest()[:6] + ".html")
