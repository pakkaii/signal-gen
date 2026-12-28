"""masked.py FILE.txt PATTERN [context]: prints matching lines with every amount masked (years 20xx, dates and one-digit numbers kept)."""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
def mask(s):
    s = re.sub(r"(?<![\d.,])(20[12]\d|Q?[1-4]Q?)(?![\d.,]\d|\d|%)", lambda m: "<" + m.group(0).translate(str.maketrans("0123456789", "abcdefghij")) + ">", s)
    s = re.sub(r"(January|February|March|April|May|June|July|August|September|October|November|December) (\d\d?)\b", lambda m: m.group(1) + " <" + m.group(2).translate(str.maketrans("0123456789", "abcdefghij")) + ">", s)
    s = re.sub(r"\d[\d,]*\.?\d*", "#", s)
    return re.sub(r"<([^<>]*)>", lambda m: m.group(1).translate(str.maketrans("abcdefghij", "0123456789")) if re.fullmatch(r"Q?[a-j]+Q?", m.group(1)) else m.group(0), s)
if __name__ == "__main__":
    L = open(sys.argv[1], encoding="utf8", errors="replace").read().splitlines(); c = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    show = set()
    for i, l in enumerate(L):
        if re.search(sys.argv[2], l): show |= set(range(max(0, i - c), min(len(L), i + c + 1)))
    p = None
    for i in sorted(show):
        if p is not None and i != p + 1: print("--")
        print(i, re.sub(r"\s{3,}", "   ", mask(L[i]))); p = i
