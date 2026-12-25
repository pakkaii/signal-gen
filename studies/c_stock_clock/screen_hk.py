"""Screening: one early annual results paper per Hong Kong candidate. Shows only sentences on the good's share of cost, stock method, stock days and hedging.
Any sentence with the words gross, margin, profit, revenue, turnover of the group or sales amount has its digits hidden."""
import csv, re, sys, io
from net import fetch, DATA
import pdfplumber, logging; logging.disable(30)
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
W = dict(texhong='2013-02-28', weiqiao='2013-03-15', leoch='2013-03-28', jiangnan='2013-02-19', fountain='2014-03-21', tsl='2013-05-30')
K = dict(texhong='cotton', weiqiao='cotton', leoch='lead ', jiangnan='copper', fountain='cotton|yarn', tsl='gold')
T = {(r[0], r[1]): r for r in csv.reader(open(DATA / 'hk/titles.csv', encoding='utf-8'))}
for n, d in W.items():
    r = T[n, d]; s, h, b = fetch('https://www1.hkexnews.hk' + r[3], DATA / f'hk/screen/{n}_{d}.pdf')
    t = ' '.join((p.extract_text() or '') for p in pdfplumber.open(io.BytesIO(b)).pages); t = re.sub(r'\s+', ' ', t)
    print(f'\n######## {n} {d} {s} {len(t)} characters')
    for x in re.split(r'(?<=[a-z\)])\. (?=[A-Z])', t):
        lo = x.lower()
        if len(x) > 900 or not (re.search(K[n], lo) and re.search(r'cost|raw material|hedg|futures|loan', lo) or re.search(r'inventor(y|ies)', lo) and re.search(r'days|first-in|weighted average', lo) or re.search(r'cost of (sales|goods sold)', lo) and '%' in lo): continue
        if re.search(r'gross|margin|profit|revenue|sales (amount|increase|decrease)', lo): x = re.sub(r'\d', '#', x)
        print(' -', x[:600])
