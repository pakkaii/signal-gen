"""masked.py FILE PATTERN [context]: lines of a saved release that match, every amount masked."""
import re, sys, html
sys.stdout.reconfigure(encoding="utf-8")
def text(f):
    t = open(f, encoding="utf8", errors="replace").read()
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
    t = re.sub(r"(?i)</(p|div|tr|table)>|<br[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return [re.sub(r"[ \t\xa0]+", " ", l).strip() for l in t.splitlines() if l.strip()]
def mask(s):
    return re.sub(r"\d", "#", s)
if __name__ == "__main__":
    L = text(sys.argv[1]); c = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    show = set()
    for i, l in enumerate(L):
        if re.search(sys.argv[2], l): show |= set(range(max(0, i - c), min(len(L), i + c + 1)))
    for i in sorted(show): print(i, mask(L[i])[:400])
