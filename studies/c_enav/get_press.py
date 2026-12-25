"""Saves ENAV's own results press releases for 2016 to 2019 (for traffic remarks and dates). Files stay in data/."""
import glob, re, sys, urllib.parse as up, net
L = {}
for f in glob.glob("data/pages/enav_press_201*.html"):
    t = open(f, encoding="utf-8").read()
    for m in re.finditer(r'(?s)<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', t[t.find("news-filter-control"):]):
        x = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m[2])).strip()
        if re.search(r"first (nine|half)|preliminary results|first nine months|Q1 201|first quarter|grows? in Q1", x, re.I): L[m[1]] = x
for u, x in L.items():
    d = net.DATA / "enav_press" / (re.sub(r"\W+", "_", u.split("/")[-1])[:70] + ".html"); s, h, b = net.fetch(up.urljoin("https://www.enav.it", u), d)
    print(s, len(b), d.name, "|", x[:90], flush=True)
    if s in (401, 403, 418, 429): sys.exit("refused: stop")
