"""Exploration: fetch one URL (no saving unless a name is given) and list links matching a pattern."""
import pathlib, sys, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
url, pat = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
st, h, b = fetch(url, DATA/'probe'/sys.argv[3] if len(sys.argv) > 3 else None)
t = b.decode('utf-8', 'replace'); print(st, len(b))
if pat:
    for l in sorted(set(re.findall(r'(?:href|src)="([^"]+)"', t))):
        if re.search(pat, l, re.I): print(l)
else:
    print(t[:1500])
