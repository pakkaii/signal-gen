"""masked.py FILE PATTERN [context]: prints matching lines with every amount masked; years and day-month dates are kept."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
def text(f): return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
def mask(s):
    keep = r"\d{1,2}\.\d{1,2}\.\d{4}|\b(19|20)\d\d\b(?![,.]\d)|\d{1,2}(?=\.? (January|February|March|April|May|June|July|August|September|October|November|December))|(?<=[Qq])\d|\b\d{1,2}(?= months)"
    out, i = "", 0
    for m in re.finditer(keep, s): out += re.sub(r"\d", "#", s[i:m.start()]) + m.group(0); i = m.end()
    return out + re.sub(r"\d", "#", s[i:])
if __name__ == "__main__":
    L = text(sys.argv[1]).splitlines(); c = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    show = set()
    for i, l in enumerate(L):
        if re.search(sys.argv[2], l, re.I): show |= set(range(max(0, i - c), min(len(L), i + c + 1)))
    p = None
    for i in sorted(show):
        if p is not None and i != p + 1: print("--")
        print(re.sub(r"\s{3,}", "   ", mask(L[i]))); p = i
