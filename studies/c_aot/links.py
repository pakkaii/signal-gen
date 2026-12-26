"""links.py FILE [pattern]: lists the links of a saved page (address and text only)."""
import re, sys, html
sys.stdout.reconfigure(encoding="utf-8")
t = open(sys.argv[1], encoding="utf-8", errors="replace").read(); p = sys.argv[2] if len(sys.argv) > 2 else "."
seen = set()
for h, x in re.findall(r'<a[^>]*?href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', t, re.S):
    x = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", x))).strip()
    if (h, x) not in seen and re.search(p, h + " " + x, re.I): seen.add((h, x)); print(h, "|", x[:90])
