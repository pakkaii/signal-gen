"""Plain text of a saved page: text.py FILE [regex] - prints lines, optional filter with context."""
import re, sys, html
def plain(p):
    t = open(p, encoding="utf8", errors="replace").read()
    t = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", t)
    t = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/a)[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(x for x in (re.sub(r"[ \t\r]+", " ", y).strip() for y in t.split("\n")) if x)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    print(plain(sys.argv[1]))
