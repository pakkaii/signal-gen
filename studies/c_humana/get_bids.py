"""Downloads the yearly 'Parts C & D announcement' (national average bid) linked on each CMS ratebook page."""
import re, sys
from net import fetch, DATA
for y in range(2017, 2024):
    p = DATA / f'news/rb{y}.html'
    if not p.exists(): print(y, 'no page'); continue
    L = re.findall(r'<a href="([^"?]*)"[^>]*>([^<]*)', p.read_text(encoding='utf-8')); c = [u for u, t in L if re.search(r'part ?s? ?c.*d.*announce|partdandmabench|bid amount|announcement', u + ' ' + t, re.I) and u.lower().endswith(('.pdf', '.zip'))]
    print(y, c)
    for i, u in enumerate(c): print(fetch('https://www.cms.gov' + u if u.startswith('/') else u, DATA / f'news/bid{y}_{i}{u[-4:].lower()}')[0])
