"""List the links of a saved page: links.py data/file.html [filter]"""
import re, sys, html
t = open(sys.argv[1], encoding='utf-8', errors='replace').read(); f = sys.argv[2].lower() if len(sys.argv) > 2 else ''
print(len(t)); seen = set()
for a, b in re.findall(r'<a\b[^>]*?href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', t, re.S):
    b = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', b))).strip()
    if (a, b) in seen or f not in (a + b).lower(): continue
    seen.add((a, b)); print(a, '|', b[:120])
