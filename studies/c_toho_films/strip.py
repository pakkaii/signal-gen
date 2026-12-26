"""strip.py FILE [from] [to] [--mask]: readable text of a saved page"""
import re, sys, html
def text(b):
    s = b.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style).*?</\1>", "", s)
    s = re.sub(r"(?i)<(br|/p|/tr|/li|/div|/h\d)[^>]*>", "\n", s); s = re.sub(r"(?i)</t[dh]>", " | ", s)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    return "\n".join(l for l in (re.sub(r"[ \t\u3000\r]+", " ", x).strip() for x in s.split("\n")) if l)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t = text(open(sys.argv[1], "rb").read())
    if "--mask" in sys.argv: t = re.sub(r"[\d０-９]", "#", t)
    a = [int(x) for x in sys.argv[2:] if x.isdigit()]
    print(t[a[0] if a else 0: a[1] if len(a) > 1 else None])
