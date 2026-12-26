"""Downloads every quarterly report on the company's own list (data/list/all.html), 10 s apart, stops at the first refusal."""
import html, pathlib, re, sys, urllib.parse
from net import fetch
D = pathlib.Path(__file__).resolve().parent / 'data'
t = (D / 'list/all.html').read_text(encoding='utf8', errors='replace'); U = []
for m in re.finditer(r'href="([^"]+)"', t):
    u = html.unescape(m[1]); r = re.search(r'redirect=([^&]+)', u); u = (urllib.parse.unquote(r[1]) if r else u).replace('http://', 'https://')
    if '/misc/qr/' in u and u not in U: U.append(u)
print(len(U), 'reports')
for u in U:
    s, h, b = fetch(u, D / 'reports' / u.split('/')[-1]); print(s, len(b), u.split('/')[-1], flush=True)
    if s in (401, 403, 429, 503) or not isinstance(s, int): sys.exit('refused: stop')
