"""Mettis post sitemaps (named in its robots.txt): only to find the addresses of its monthly oil-sales news."""
import net
net.DEFAULT_GAP = 12
bad = 0
for i in range(1, 58):
    s, h, b = net.fetch(f"https://mettisglobal.news/post-sitemap{'' if i == 1 else i}.xml", net.DATA / f"sitemaps/{i:02d}.xml")
    print(i, s, len(b), flush=True)
    if s in (401, 403, 418, 429): break
