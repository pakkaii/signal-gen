"""Lists ENAV's dated press-release titles for one year (no release is opened). list_press.py YEAR"""
import html, re, sys, net
sys.stdout.reconfigure(encoding="utf-8")
y = int(sys.argv[1]); B = "https://www.enav.it/en/media/press-releases"; seen = []; n = 0; last = 0
while n <= last:
    u = f"{B}?c%5Bmin%5D={y}-01-01&c%5Bmax%5D={y+1}-01-01&tid=0" + (f"&page={n}" if n else "")
    s, h, b = net.fetch(u, net.DATA / f"pages/enav_press_{y}_{n}.html")
    if s != 200: sys.exit(f"{s}: stop")
    t = b.decode("utf-8", "replace"); t = t[t.find("news-filter-control"):]
    last = max([int(x) for x in re.findall(r"page=(\d+)", t)] + [0])
    for m in re.finditer(r'(?s)<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', t):
        x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m[2]))).strip()
        if re.search(r"result|financial|approv|report|quarter|half|months", x, re.I): print(n, "|", x[:160], "|", m[1][-90:], flush=True)
    n += 1
