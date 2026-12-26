"""text.py FILE [--mask] : the body text of one saved release. --mask hides every amount."""
import html, re, sys
def body(f):
    t = open(f, encoding="utf-8", errors="replace").read()
    i = t.find("<article"); 
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
    t = re.sub(r"(?i)</?(p|br|div|tr|h\d|li)[^>]*>|plaintextseparator", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", " | ", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t)).replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", re.sub(r"\s*\n\s*", "\n", t))
def mask(s):
    return re.sub(r"\d+(?:[ .,]\d+)*(?=\s*(?:%|pros|milj|mil|eur|per|me\b|kpl|nah|€))", "#", s, flags=re.I)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    b = body(sys.argv[1]); print(mask(b) if "--mask" in sys.argv else b)
