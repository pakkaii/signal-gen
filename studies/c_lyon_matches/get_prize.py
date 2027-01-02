"""UEFA prize lists by season from the German Wikipedia's competition pages (CC BY-SA)."""
import net, re, html
s, h, b = net.fetch("https://de.wikipedia.org/robots.txt", net.DATA / "wiki" / "robots_de.txt"); print("robots", s)
for c, y in (("Champions",2015),("Europa",2013),("Champions",2013),("Champions",2016),("Europa",2016),("Europa",2017),("Champions",2018),("Europa",2021),("Europa",2024),("Europa",2025)):
    s, h, b = net.fetch(f"https://de.wikipedia.org/wiki/UEFA_{c}_League_{y}/{(y+1)%100:02d}", net.DATA / "wiki" / f"de_{c}_{y}.html")
    print("=====", c, y, s, len(b), flush=True)
    if s != 200: break
    t = re.sub(r"(?s)<(style|script|sup)\b.*?</\1>", "", b.decode("utf8"))
    z = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"</(tr|li|p|h\d)>", "\n", t)))
    for l in z.split("\n"):
        if re.search(r"(€|Euro\b|EUR|Mio)", l) and re.search(r"\d", l): print("  ", re.sub(r"\s+", " ", l)[:420])
