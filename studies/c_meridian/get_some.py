"""Fetches a few named reports ahead of the long download: get_some.py m_2410 m_2411"""
import csv, sys
from net import fetch, DATA
L = dict(csv.reader(open(DATA / 'reports_list.csv', encoding='utf-8')))
for n in sys.argv[1:]:
    s, h, b = fetch(L[n], DATA / 'mor' / (n + '.pdf')); print(n, s, len(b), flush=True)
