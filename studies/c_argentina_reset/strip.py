"""Print a saved web page as text, or its links (--links PATTERN)."""
import html, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
if "--links" in sys.argv:
    p = sys.argv[sys.argv.index("--links") + 1]
    seen = []
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t, re.S | re.I):
        s = m.group(1) + " | " + re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", m.group(2))).strip()
        if re.search(p, s, re.I) and s not in seen:
            seen.append(s)
    print("\n".join(seen))
else:
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S | re.I)
    t = html.unescape(re.sub("<[^>]+>", "\n", t))
    print(re.sub(r"\n\s*\n+", "\n", t))
