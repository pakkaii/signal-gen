"""Porsche SE's urgent notices listed on its own page, one at a time."""
import re, html
from net import fetch, DATA
p = (DATA / "details.html").read_text(encoding="utf-8")
for l in dict.fromkeys(re.findall(r'href="(/en/investor-relations/finanznachrichten/ad-hoc-nachrichten/details\?newsId=[^"]+)"', p)):
    l = html.unescape(l); i = re.search(r"newsId=(\d+)", l)[1]
    print(i, fetch("https://www.porsche-se.com" + l, DATA / "adhoc" / f"{i}.html")[0], flush=True)
