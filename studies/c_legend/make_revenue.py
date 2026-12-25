"""Reads Legend's saved papers (data/txt) and writes revenue.csv, RMB million, one row per paper: group revenue (total line of the income statement) and the Lenovo ('IT') segment's revenue from outside customers, for the period and for the year-ago column.
new_disc = 1 where the income statement has a line for discontinued operations that covers a business the paper before it still included (only the yearly paper for 2016: the property business sold to Sunac).
The FY2014 row comes from the listing prospectus, read by hand (page given)."""
import csv, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; T = H / 'data' / 'txt'; O = []
num = lambda s: [int(x.replace(',', '')) / 1000 for x in re.findall(r'\d{1,3}(?:,\d{3})+', s)]
def lines(f):
    p = 0
    for l in open(f, encoding='utf-8'):
        if l.startswith('#### page'): p = int(l.split()[-1])
        else: yield p, l.strip()
O.append(['FY2014', 289475.832, 272343.938, 243957.661, 230505.31, 0, '2015-06-16', '06:37', 'https://www1.hkexnews.hk/listedco/listconews/sehk/2015/0616/ltn20150616019.pdf', '484, 533, 366'])
for d in csv.DictReader(open(H / 'documents.csv', encoding='utf-8')):
    if d['kind'] != 'results' or d['title'] == 'GLOBAL OFFERING': continue
    y = re.findall(r'20\d\d', d['title'])[-1]; per = f'FY{y}' if 'annual' in d['title'].lower() else f'{y}H1'; stem = pathlib.Path(d['file']).stem
    main = list(lines(T / f'results_{stem}.txt')); seg = main + list(lines(T / f'side_{stem}.txt'))
    pg, l = next(x for x in main if re.match(r'Total revenue ', x[1]) and len(num(x[1])) == 2); tot, totp = num(l)
    S = [(p, num(l)) for p, l in seg if re.match(r'(Sales\S* .*)?(to external )?customers \d', l) and len(num(l)) >= 6]
    assert len(S) == 2, (per, len(S)); disc = any(re.match(r'Profit from discontinued operations for the (year|period) \d', l) for _, l in main)
    O.append([per, tot, S[0][1][0], totp, S[1][1][0], int(disc), d['date'], d['time_hk'], 'https://www1.hkexnews.hk' + d['link'], f'{pg}, {S[0][0]}, {S[1][0]}'])
    assert .8 < S[0][1][0] / tot < 1 and .8 < S[1][1][0] / totp < 1, per
with open(H / 'revenue.csv', 'w', newline='', encoding='utf-8') as o:
    w = csv.writer(o); w.writerow(['paper', 'total', 'lenovo', 'total_prior', 'lenovo_prior', 'new_disc', 'release', 'time_hk', 'link', 'pages']); w.writerows(O)
for r in O: print(r[:7], r[9])
