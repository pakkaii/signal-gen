"""Print the visible text (and, with a second argument, links that match it) of a saved page. Usage: text.py FILE [linkregex]"""
import re, sys
t = open(sys.argv[1], "rb").read()
for enc in ("utf-8", "cp932", "euc-jp"):
    try:
        t = t.decode(enc); break
    except UnicodeDecodeError:
        pass
else:
    t = t.decode("utf-8", "replace")
if len(sys.argv) > 2:
    for h, a in re.findall(r'(?s)<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t):
        a = re.sub(r"<[^>]+>|\s+", " ", a).strip()
        if re.search(sys.argv[2], h + " " + a):
            print(h, "|", a[:120])
else:
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
    print(re.sub(r"\s*\n\s*", "\n", re.sub("<[^>]+>", "", t)))
