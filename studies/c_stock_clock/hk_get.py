"""After the freeze: downloads the results announcements of the five Hong Kong members (HKEXnews; permission reported by the owner on 21 Dec 2026). Files stay in data/."""
import csv, re, sys
from net import fetch, DATA
sys.stdout.reconfigure(encoding='utf-8')
R = [r for r in csv.reader(open(DATA / 'hk/titles.csv', encoding='utf-8')) if r[0] != 'tsl' and r[1] >= '2011-02' and re.search(r'results', r[2], re.I) and not re.search('estimated', r[2], re.I)]
print(len(R), flush=True)
for r in R:
    s, h, b = fetch('https://www1.hkexnews.hk' + r[3], DATA / f"hk/pdf/{r[0]}_{r[1]}_{r[3].rsplit('/', 1)[1]}")
    if s != 200: print(s, r, flush=True)
    if s in (401, 403, 418, 429): sys.exit('refused: stop')
print('done', flush=True)
