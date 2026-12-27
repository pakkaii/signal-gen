"""masked.py FILE : prints matching lines with every amount masked (used before the rules were fixed)."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
def text(f):
    return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
def mask(s):
    s = re.sub(r"(?<!\d)(20[12]\d)(?![\d.,%])", lambda m: "Y" + chr(65 + int(m[1][2])) + chr(65 + int(m[1][3])), s)
    s = re.sub(r"\d", "#", s)
    s = re.sub(r"[#.,]*#", "#", s)
    return re.sub(r"Y([A-J])([A-J])", lambda m: "20%d%d" % (ord(m[1]) - 65, ord(m[2]) - 65), s)
if __name__ == "__main__":
    L = text(sys.argv[1]).splitlines(); c = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    show = set()
    for i, l in enumerate(L):
        if re.search(sys.argv[2], l, re.I): show |= set(range(max(0, i - c), min(len(L), i + c + 1)))
    p = None
    for i in sorted(show):
        if p is not None and i != p + 1: print("--")
        print(re.sub(r"\s{3,}", "  ", mask(L[i]))); p = i
