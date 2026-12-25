"""strip.py FILE [regex] [width]: text of a saved page; with a regex, only the places that match."""
import html, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
b = open(sys.argv[1], "rb").read()
try: t = b.decode("utf8")
except UnicodeDecodeError: t = b.decode("cp932", "replace")
t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
if len(sys.argv) > 2 and sys.argv[2] == "links":
    for h, x in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', t, flags=re.S):
        x = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x)).strip()
        if len(sys.argv) < 4 or re.search(sys.argv[3], h + " " + x, flags=re.I): print(h, "|", x)
    sys.exit()
t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
if len(sys.argv) > 2:
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    for m in re.finditer(sys.argv[2], t, flags=re.I): print("...", t[max(0, m.start() - w):m.end() + w])
else: print(t)
