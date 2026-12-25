"""links.py FILE [regex]: list links and visible text of a saved page (exploration helper)."""
import re, sys, html
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
b = open(sys.argv[1], "rb").read()
t = b.decode("utf-8", "replace")
if t.count("�") > 50: t = b.decode("cp932", "replace")
t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
if len(sys.argv) > 2:
    for h, x in re.findall(r'(?s)<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', t):
        x = re.sub(r"\s+", " ", re.sub("<.*?>", " ", x)).strip()
        if re.search(sys.argv[2], h + " " + x): print(h, "|", x[:100])
else:
    print(re.sub(r"\s*\n\s*", "\n", html.unescape(re.sub("<.*?>", " ", t)))[:9000])
