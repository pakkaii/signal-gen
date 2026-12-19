"""Fetch one Wayback Machine capture (URL given on the command line) into data/wb/ and list its links that match a word."""
import pathlib, sys, re, hashlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
url, word = sys.argv[1], sys.argv[2]
out = DATA / "wb"; out.mkdir(parents=True, exist_ok=True)
st, h, b = fetch(url, out / (hashlib.md5(url.encode()).hexdigest()[:12] + ".html"))
print(st, len(b))
for l in sorted(set(re.findall(r'href="([^"]+)"', b.decode('utf-8', 'replace')))):
    if re.search(word, l, re.I): print(l)
