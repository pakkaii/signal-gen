"""Shows the layout of a few notices with every digit masked (before the formulas are frozen)."""
import re, sys, subprocess, html, net, urllib.parse as up
from concurrent.futures import ThreadPoolExecutor
U = [('dom_peek_2015Q1', 'https://inwestor.domd.pl/pl/file/Wstepna_informacja_o_wynikach_za_Q1_2015[1].pdf'), ('dom_peek_2018Q3', None), ('dom_peek_xlsx', None),
     ('tvs_peek_2016', None), ('tvs_peek_2019', None), ('tvs_peek_2025', None)]
def links(k): return list(dict.fromkeys(re.findall(r'href="([^"]+)"', open(f'data/{k}.html', encoding='utf-8', errors='replace').read())))
def find(k, p): return next(x for x in links(k) if re.search(p, up.unquote(html.unescape(x))))
J = {'inwestor.domd.pl': [('dom_2015Q1.pdf', find('dom_events', 'Q1_2015')), ('dom_2018Q3.pdf', find('dom_events', 'Q3 2018')), ('dom_2021Q3.pdf', find('dom_events', 'za Q3 2021')), ('dom_figures.xlsx', find('dom_figures', 'xlsx'))],
     'www.tvsmotor.com': [('tvs_2016-06.html', find('tvs_press', 'june-2016')), ('tvs_2019-11.html', find('tvs_press', 'november-2019')), ('tvs_2025-11.html', find('tvs_press', 'november-2025')), ('tvs_2022-12.html', find('tvs_press', 'December-2022'))]}
def go(h):
    for n, x in J[h]:
        u = up.urljoin(f'https://{h}/', html.unescape(x)); u = up.quote(up.unquote(u), safe=':/'); s, _, b = net.fetch(u, net.DATA / 'peek' / n); print(n, s, len(b))
with ThreadPoolExecutor(2) as ex: list(ex.map(go, J))
