"""masked.py FILE PATTERN [context]: prints lines that match, with every amount masked.
Years, months and 1-2 digit numbers followed by a date word are kept; everything else becomes #."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
def text(f):
    return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
def mask(s):
    s = re.sub(r"[△▲\-−]?\d[\d,]*\.?\d*(?!\d*\s*[年月日期%％社]|\s*(January|February|March|April|May|June|July|August|September|October|November|December))", "#", s)
    return re.sub(r"\d+\.\d+|\d+(?=[%％])", "#", s)
if __name__ == "__main__":
    L = text(sys.argv[1]).splitlines(); c = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    show = set()
    for i, l in enumerate(L):
        if re.search(sys.argv[2], l): show |= set(range(max(0, i - c), min(len(L), i + c + 1)))
    p = None
    for i in sorted(show):
        if p is not None and i != p + 1: print("--")
        print(re.sub(r"\s{3,}", "  ", mask(L[i]))); p = i
