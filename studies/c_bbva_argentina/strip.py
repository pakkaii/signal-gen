"""Helper: visible text of a saved page.  strip.py FILE [start-word] [chars]"""
import html, re, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
t = pathlib.Path(sys.argv[1]).read_bytes().decode("utf-8", "replace")
t = re.sub(r"(?s)<(script|style|svg|noscript).*?</\1>", " ", t)
if "--links" in sys.argv:
    for h, x in re.findall(r'(?s)<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', t):
        print(h, "|", " ".join(re.sub("<[^>]+>", " ", x).split())[:120])
    sys.exit()
t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
t = re.sub(r"[ \t\xa0]+", " ", t); t = re.sub(r"\s*\n\s*", "\n", t)
if len(sys.argv) > 2:
    i = t.find(sys.argv[2]); t = t[max(i, 0):]
print(t[:int(sys.argv[3]) if len(sys.argv) > 3 else 6000])
