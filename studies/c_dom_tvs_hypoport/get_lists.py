"""Saves the companies' own list pages. Prints titles only."""
import re, net
from concurrent.futures import ThreadPoolExecutor
U = {'dom_events': 'https://inwestor.domd.pl/pl/wydarzenia-korporacyjne', 'dom_current': 'https://inwestor.domd.pl/pl/raporty-biezace', 'dom_quarterly': 'https://inwestor.domd.pl/pl/raporty-kwartalne', 'dom_half': 'https://inwestor.domd.pl/pl/raporty-polroczne', 'dom_annual': 'https://inwestor.domd.pl/pl/raporty-roczne', 'dom_slides': 'https://inwestor.domd.pl/pl/prezentacje', 'dom_figures': 'https://inwestor.domd.pl/pl/podstawowe-dane-finansowe',
     'tvs_press': 'https://www.tvsmotor.com/media/press-release', 'hypo_press': 'https://www.hypoport.de/presse/', 'hypo_ir': 'https://www.hypoport.de/investor-relations/finanzkennzahlen/', 'hypo_reports': 'https://www.hypoport.de/investor-relations/'}
if __name__ == '__main__':
    by = {}
    for k, u in U.items(): by.setdefault(u.split('/')[2], []).append((k, u))
    def go(L):
        for k, u in L: s, h, b = net.fetch(u, net.DATA / f'{k}.html'); print(k, s, len(b))
    with ThreadPoolExecutor(3) as ex: list(ex.map(go, by.values()))
