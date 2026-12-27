"""masked.py FILE PATTERN [context]: prints matching lines of a saved document with digits hidden (dates and quarter labels kept),
so that layouts can be read before the rules are fixed."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
def text(f): return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
MON = "January|February|March|April|May|June|July|August|September|October|November|December"
KEEP = re.compile(rf"\b(?:Q[1-4]|20[12]\d|(?:{MON}) \d{{1,2}}|\d{{1,3}} ?MW)\b")
def mask(s):
    out, i = "", 0
    for m in KEEP.finditer(s): out += re.sub(r"\d", "#", s[i:m.start()]) + m.group(); i = m.end()
    return re.sub(r"\s{3,}", "  ", out + re.sub(r"\d", "#", s[i:]))
if __name__ == "__main__":
    L = text(sys.argv[1]).splitlines(); c = int(sys.argv[3]) if len(sys.argv) > 3 else 0; pg = 1; P = []
    for l in L: pg += l.count("\f"); P.append(pg)
    show = sorted({j for i, l in enumerate(L) if re.search(sys.argv[2], l) for j in range(max(0, i - c), min(len(L), i + c + 1))})
    for i in show: print(P[i], mask(L[i])[:260])
