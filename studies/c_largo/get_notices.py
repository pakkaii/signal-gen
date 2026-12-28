"""Largo's own early notices, as republished on 6ix.com (robots file invites automated reading; terms page holds only a cookie policy).
Usage: get_notices.py YYYY-MM-DD ... Saves data/notices/<date>.html (kept local). Links come from the saved news list."""
import re, sys, glob, html
from net import fetch, DATA
def links():
    out = {}
    for f in sorted(glob.glob(str(DATA / 'web' / '6ix_list*.html'))):
        t = open(f, encoding='utf8').read()
        for m in re.finditer(r'href="(/news/[^"]+)"', t):
            d = re.search(r'\d{4}-\d\d-\d\d', re.sub(r'<[^>]+>', ' ', t[m.end():m.end() + 3000]))
            if d: out.setdefault(m.group(1), d.group(0))
    return out
def text(p):
    t = re.sub(r'(?is)<(script|style).*?</\1>', ' ', open(p, encoding='utf8').read())
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
if __name__ == '__main__':
    L = links(); want = sys.argv[1:]
    for u, d in sorted(L.items(), key=lambda k: k[1]):
        if d in want and re.search(r'produc|sales|operational|guidance|update|results|shipment', u) and not re.search('to-release|meeting|report$', u):
            p = DATA / 'notices' / f"{d}_{list(x for x in L if L[x] == d).index(u)}.html"
            s, h, b = fetch('https://6ix.com' + u, p)
            print(d, p.name, s, len(b), u[6:90], flush=True)
            if s != 200: sys.exit('stopped')
