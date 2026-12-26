"""masked.py FILE PATTERN [context]: lines of a saved report that match, with every number and growth word hidden
except dates. Used before the rules were committed."""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from text import body
sys.stdout.reconfigure(encoding="utf-8")
def mask(s):
    s = re.sub(r"(\d{1,2}\.\d{1,2}\.(?:\d{4})?)|\d[\d .,]*", lambda m: m.group(1) or "# ", s)
    return re.sub(r"(?i)\b(kasvo\w*|nous\w*|lask\w*|vähen\w*|heiken\w*|piene\w*|paran\w*|suurem\w*|vahvist\w*)\b", "~", s)
if __name__ == "__main__":
    L = body(sys.argv[1]).splitlines(); c = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    keep = {j for i, l in enumerate(L) if re.search(sys.argv[2], l, re.I) for j in range(max(0, i - c), min(len(L), i + c + 1))}
    p = None
    for i in sorted(keep):
        if p is not None and i != p + 1: print("--")
        print(mask(L[i])[:900]); p = i
