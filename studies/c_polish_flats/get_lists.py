"""List pages: biznesradar news lists of the three companies, and Lokum's own list of current reports.
One request at a time per host (net.py, 10 s); any answer other than 200 ends that host for good."""
import sys, re, pathlib
from net import fetch, DATA
which = sys.argv[1]
def get(url, name):
    s, h, b = fetch(url, DATA / name)
    if s != 200:
        print("STOP", s, url); sys.exit(1)
    return b.decode("utf8", "replace")
if which == "br":
    for t in ("LKD", "ATAL", "DVL"):
        first = get(f"https://www.biznesradar.pl/wiadomosci/{t},1" if t != "LKD" else "https://www.biznesradar.pl/wiadomosci/LKD,1", f"lists/{t}_1.html")
        n = max([int(x) for x in re.findall(r"/wiadomosci/[^\",/]+,(\d+)", first)] + [1])
        print(t, "pages", n)
        for i in range(2, n + 1):
            get(f"https://www.biznesradar.pl/wiadomosci/{t},{i}", f"lists/{t}_{i}.html")
else:
    i, seen = 1, set()
    while True:
        t = get(f"https://inwestor.lokum-deweloper.pl/pl/raporty/page/{i}/", f"lists/lokum_page_{i}.html") if i > 1 else (DATA / "lokum_reports_page.html").read_text(encoding="utf8", errors="replace")
        links = set(re.findall(r'href="(https://inwestor\.lokum-deweloper\.pl/pl/raporty/[^"/]+/)"', t))
        nxt = f"/raporty/page/{i+1}/" in t
        print(i, len(links), len(links - seen), nxt, flush=True)
        if not nxt or not (links - seen): break
        seen |= links; i += 1
