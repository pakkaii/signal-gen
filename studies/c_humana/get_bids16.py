"""Same as get_bids.py for the 2016 and 2015 ratebook pages (2016 bid is the base for January 2017)."""
import re
from net import fetch, DATA
for y in (2016, 2015):
    p = DATA / f'news/rb{y}.html'
    print(y, fetch(f'https://www.cms.gov/medicare/health-plans/medicareadvtgspecratestats/ratebooks-and-supporting-data-items/{y}rates', p)[0])
    L = re.findall(r'<a href="([^"?]*)"[^>]*>([^<]*)', p.read_text(encoding='utf-8')); c = [u for u, t in L if re.search(r'part ?s? ?c.*d.*announce|partdandmabench|bid amount|announcement', u + ' ' + t, re.I) and u.lower().endswith('.pdf')]
    print(c)
    for i, u in enumerate(c[:2]): print(fetch('https://www.cms.gov' + u if u.startswith('/') else u, DATA / f'news/bid{y}_{i}.pdf')[0])
