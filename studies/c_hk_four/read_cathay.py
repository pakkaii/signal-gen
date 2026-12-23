"""Cathay's June and December notices, by position on the page -> data/cathay_rows.csv: year-to-date passenger traffic (RPK, thousand), cargo and mail traffic (RFTK, thousand) and their printed yearly changes.
Proved: the regions add up to the RPK total (to 2022); year-to-date over last year's printed one gives the printed change."""
import pathlib, re, sys
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent; O = []; SHOW = '--show' in sys.argv
N = r'^\d{1,3}(,\d{3})+$|^\d{1,3}$'; P = r'^[+-]?\d[\d,]*\.?\d*%$'
num = lambda s: float(re.sub('[,%+]', '', s))
for f in sorted((H / 'data/cathay/monthly').glob('*.pdf')):
    with pdfplumber.open(f) as d:
        pg = next(p for p in d.pages if re.search(r'% ?Change', p.extract_text() or '') and re.search('Cumulative', p.extract_text()))
        W = pg.extract_words(x_tolerance=1.5, y_tolerance=2)
    ws = sorted(W, key=lambda w: (w['top'], w['x0'])); L = []
    for w in sorted(W, key=lambda w: (w['top'] + w['bottom']) / 2):
        y = (w['top'] + w['bottom']) / 2
        if L and abs(L[-1][0] - y) <= 3.5: L[-1][1].append(w)
        else: L.append([y, [w]])
    T = [' '.join(w['text'] for w in sorted(g, key=lambda w: w['x0'])) for y, g in L]
    if SHOW: print('== ' + f.name[:8], *T[:40], sep='\n   ')
    r = dict(date=f.name[:8], file=f.name); reg = []
    for i, t in enumerate(T):
        if re.fullmatch(r'Revenue (Passenger|Freight Tonne)', t): t += ' ' + T[i + 1]      # label on its own line, numbers on the next
        v = [num(x) for x in re.findall(r'(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d,.%])', t)]; p = [num(x) for x in re.findall(r'[+-]?\d[\d,]*\.?\d*(?=%)', t)]
        if re.match(r'RPK Total', t) or (re.match(r'Revenue Passenger', t) and 'rpk' not in r): r.update(rpk=v[-1] if len(v) > 1 else None, rpk_pct=p[-1] if len(p) == 2 else None, regions=sum(reg), n=len(reg))
        elif re.match(r'(Cargo (and mail )?revenue tonne|Revenue Freight)', t) and 'cargo' not in r: r.update(cargo=v[-1] if len(v) > 1 else None, cargo_pct=p[-1] if len(p) == 2 else None, line=t)
        elif 'rpk' not in r and len(v) == 2: reg.append(v[1])
    O.append(r)
d = pd.DataFrame(O); d['half'] = pd.PeriodIndex(pd.to_datetime(d.date), freq='M') - 1; d['sum_ok'] = (d.regions - d.rpk).abs() <= 5
for k in ('rpk', 'cargo'): d[k + '_calc'] = [round((x / dict(zip(d.half, d[k])).get(h - 12, float('nan')) - 1) * 100, 1) for x, h in zip(d[k], d.half)]
d.to_csv(H / 'data/cathay_rows.csv', index=False); pd.set_option('display.width', 220); print(d[['date', 'rpk', 'rpk_pct', 'rpk_calc', 'sum_ok', 'n', 'cargo', 'cargo_pct', 'cargo_calc']].to_string())
