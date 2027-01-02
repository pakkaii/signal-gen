"""show_terms.py FILE [--links]: page text, or only its links (so that no figure on a home page is read)."""
import html, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
if "--links" in sys.argv:
    for h, x in sorted(set(re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t, re.S))):
        x = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip()
        print(re.sub(r"\d", "#", x)[:70], "|", h)
else:
    t = re.sub(r"<(script|style).*?</\1>", "", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    print(re.sub(r"\s*\n\s*", "\n", t))
