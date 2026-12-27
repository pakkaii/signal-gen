"""The State Council's app pages reprint the bureau's ten-day notice (table as a picture) and link to the two notices before it.
Follows only those links, always the older of the two, from a start page back to a stop month. Stops at the first answer other than 200.
walk_gov.py START_URL YYYYMM(stop)"""
import re, sys, net
url, stop = sys.argv[1], sys.argv[2]
RX = re.compile(r"（?(20\d\d)年(\d+)月(\d+)日?[-—－至](\d+)日?")
while url:
    m = re.search(r"/gov/(\d{6})/(\d\d)/(\d+)/", url)
    dest = net.DATA / "prices" / f"app_{m.group(1)}{m.group(2)}_{m.group(3)}.html"
    s, h, b = net.fetch(url, dest)
    if s != 200:
        print(s, url); sys.exit("stop")
    t = b.decode("utf-8", "replace")
    title = re.search(r'class="articletit">([^<]*)', t).group(1)
    print(title, url, flush=True)
    d = RX.search(title)
    if d and d.group(1) + d.group(2).zfill(2) <= stop:
        break
    links = re.findall(r'<h3><a href="([^"]+)">([^<]*流通领域重要生产资料[^<]*)</a>', t)
    print("   links:", [x[1][-22:] for x in links])
    older = []
    for u, x in links:
        k = RX.search(x)
        if k and d and (int(k.group(1)), int(k.group(2)), int(k.group(3))) < (int(d.group(1)), int(d.group(2)), int(d.group(3))):
            older.append(((int(k.group(1)), int(k.group(2)), int(k.group(3))), u))
    url = min(older)[1] if older else None
