"""masked.py FILE PATTERN [context]: prints matching lines of a report with every number replaced by #.
Years 2010-2029, dates and kWp sizes on lines given with --cap are kept."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
def text(f):
    return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
def mask(s):
    keep = r"(?<![\d.,])20[12]\d(?![\d.,])"
    out, p = [], 0
    for m in re.finditer(keep, s):
        out += [re.sub(r"\d", "#", s[p:m.start()]), m.group(0)]; p = m.end()
    return "".join(out) + re.sub(r"\d", "#", s[p:])
if __name__ == "__main__":
    L = text(sys.argv[1]).splitlines(); c = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    show = set()
    for i, l in enumerate(L):
        if re.search(sys.argv[2], l): show |= set(range(max(0, i - c), min(len(L), i + c + 1)))
    p = None
    for i in sorted(show):
        if p is not None and i != p + 1: print("--")
        if L[i].strip(): print(mask(L[i])[:200])
        p = i
