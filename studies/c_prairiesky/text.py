"""text.py FILE: plain text of a saved html page (tags dropped, links optional with --links)"""
import sys, re, html
sys.stdout.reconfigure(encoding="utf-8")
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
if "--links" in sys.argv:
    for h, x in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', t, re.S):
        print(html.unescape(h), "|", re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", html.unescape(x))).strip())
else:
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S); t = re.sub(r"</(td|th)>", " | ", t)
    t = re.sub(r"</?(p|div|tr|li|h\d|br|section)[^>]*>", "\n", t)
    print(re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\xa0]+", " ", html.unescape(re.sub("<[^>]+>", "", t)))))
