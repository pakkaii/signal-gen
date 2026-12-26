"""masked.py FILE PATTERN [context]: prints matching lines of a saved document with every digit hidden,
except in FY/H labels and dates, so that layouts can be read before the rules are fixed."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
def text(f): return subprocess.run(["pdftotext", "-table", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
KEEP = re.compile(r"\b(?:FY\s?\d{2,4}|[12]H\s?-?(?:FY)?\d{2}|[HQ][1-4]|HY\d{2}|20[12]\d|(?:30|31) (?:June|December))\b")
def mask(s):
    out, i = "", 0
    for m in KEEP.finditer(s): out += re.sub(r"\d", "#", s[i:m.start()]) + m.group(); i = m.end()
    return re.sub(r"\s{3,}", "  ", out + re.sub(r"\d", "#", s[i:]))
if __name__ == "__main__":
    L = text(sys.argv[1]).splitlines(); c = int(sys.argv[3]) if len(sys.argv) > 3 else 0; pg = 1; P = []
    for l in L: P.append(pg + l.count("\f")); pg += l.count("\f")
    show = sorted({j for i, l in enumerate(L) if re.search(sys.argv[2], l) for j in range(max(0, i - c), min(len(L), i + c + 1))})
    for i in show: print(P[i], mask(L[i])[:300])
