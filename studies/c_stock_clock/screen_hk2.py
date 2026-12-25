"""Screening: annual reports, words on share of the good in cost, stock method, hedging. Digits hidden in sentences on margin, profit, revenue or sales."""
import csv, re, sys, io, pypdfium2
from net import fetch, DATA
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
K = dict(texhong='cotton', weiqiao='cotton', leoch='lead', jiangnan='copper', fountain='yarn|cotton', tsl='gold')
T = {(r[0], r[1]): r for r in csv.reader(open(DATA / 'hk/titles.csv', encoding='utf-8')) if 'report' in r[2].lower()}
for a in sys.argv[1:]:
    n, d = a.split(':'); r = T[n, d]; s, h, b = fetch('https://www1.hkexnews.hk' + r[3], DATA / f'hk/screen/{n}_{d}_ar.pdf')
    t = ' '.join(p.get_textpage().get_text_range() for p in pypdfium2.PdfDocument(b)); t = re.sub(r'\s+', ' ', t)
    print(f'\n######## {n} {d} {s} {len(t)} characters')
    for x in re.split(r'(?<=[a-z\)%])\. (?=[A-Z])', t):
        lo = x.lower()
        hit = (re.search(K[n], lo) and re.search(r'%', lo) and re.search(r'cost|raw material', lo)) or re.search(r'(first-in|weighted average) ?(,|cost|method|basis)', lo) and 'inventor' in lo or (re.search(r'hedg|futures contract|gold loan|bullion loan', lo) and re.search(K[n], lo)) or re.search(r'turnover days|inventory days', lo)
        if len(x) > 1200 or not hit: continue
        if re.search(r'gross|margin|profit|revenue|sales (amount|increase|decrease)', lo): x = re.sub(r'\d', '#', x)
        print(' -', x[:500])
