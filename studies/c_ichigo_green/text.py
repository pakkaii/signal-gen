"""Prints the visible text of a saved page. --mask hides digits; --links lists links."""
import html, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8")
t = pathlib.Path(sys.argv[1]).read_bytes().decode("utf-8", "replace")
if "--links" in sys.argv:
    for h, x in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', t, re.S): print(h, "|", re.sub(r"<[^>]+>|\s+", " ", x).strip()[:90])
    sys.exit()
t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
t = re.sub(r"(?s)<[^>]+>", "\n", t); t = re.sub(r"\s*\n\s*", "\n", html.unescape(t))
print(re.sub(r"\d", "#", t) if "--mask" in sys.argv else t)
