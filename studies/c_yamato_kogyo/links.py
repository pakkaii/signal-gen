"""links.py FILE...: prints only the links (address and label) of saved pages, no other text."""
import html, re, sys
seen = set()
for f in sys.argv[1:]:
    s = open(f, encoding="utf8", errors="replace").read()
    for h, t in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', s, re.S):
        if h in seen: continue
        seen.add(h); print(h, "|", html.unescape(re.sub(r"<[^>]+>|\s+", " ", t)).strip()[:90])
    for u in re.findall(r'src="([^"]+\.(?:js|json|xml))"', s): print("SRC", u)
