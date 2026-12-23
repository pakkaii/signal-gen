"""BYD and Great Wall monthly notices: the 'Total' row, by position on the page -> data/autos_rows.csv (month, year-to-date and, where printed, year ago).
The order of the sales and production halves is read from their headings (Great Wall swapped them). Proved by the printed yearly changes, or by the products adding up."""
import pathlib, re
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent; O = []
num = lambda s: float(s.replace(',', ''))
def lines(page, tol=3.0):
    L = []
    for w in sorted(page.extract_words(x_tolerance=1.5, y_tolerance=2), key=lambda w: (w['top'] + w['bottom']) / 2):
        y = (w['top'] + w['bottom']) / 2
        if L and abs(L[-1][0] - y) <= tol: L[-1][1].append(w)
        else: L.append([y, [w]])
    return [sorted(g, key=lambda w: w['x0']) for y, g in L]
for c in ('byd', 'gwm'):
    for f in sorted((H / f'data/{c}/monthly').glob('*.pdf')):
        with pdfplumber.open(f) as d: L = [l for p in d.pages for l in lines(p)]
        T = [' '.join(w['text'] for w in l) for l in L]; tot = [t for t in T if re.match(r'Total\b.*\d', t)]; head = [t for t in T if re.search(r'Production Volume', t) and re.search('Sales Volume', t) and not re.search('total|announce', t, re.I)]
        first = 'only' if not head else 'sales' if head[0].index('Sales') < head[0].index('Production') else 'production'
        if len(tot) == 2 and f.name[:4] in ('2015', '2016'): tot, first = tot[1:], 'only'      # 2015: two tables, production then sales (labels down the side); the year-ago check below proves it
        if not tot and c == 'byd':                                            # March and June 2026: the word sits a line lower than its numbers
            tot = ['Total ' + T[i - 1] for i, t in enumerate(T) if t.strip() == 'Total']
        if len(tot) != 1: print('CHECK totals', c, f.name[:8], tot[:4]); continue
        v = [num(x) if re.search(r'\d', x) else None for x in re.findall(r'-?\d[\d,]*\.?\d*|-{2,}', tot[0][5:])]
        n = len(v); k = n // (1 if first == 'only' else 2)
        if first != 'only' and n % 2: print('CHECK odd', c, f.name[:8], tot); continue
        s = v[:k] if first in ('only', 'sales') else v[k:]; p = v[k:] if first == 'sales' else v[:k]
        r = dict(company=c, date=f.name[:8], file=f.name, first=first, n=n, month=s[0])
        if k == 2: r.update(ytd=s[1])
        elif k == 6: r.update(month_py=s[1], ytd=s[3], ytd_py=s[4], pct=s[5])
        elif k == 5: r.update(month_py=s[1], ytd=s[2], ytd_py=s[3], pct=s[4])
        else: print('CHECK shape', c, f.name[:8], first, tot); continue
        if 'pct' in r: r['ok'] = abs((r['ytd'] / r['ytd_py'] - 1) * 100 - r['pct']) < .02
        O.append(r)
d = pd.DataFrame(O); d.to_csv(H / 'data/autos_rows.csv', index=False)
print(d.groupby(['company', 'first', 'n']).agg(files=('file', 'count'), a=('date', 'min'), b=('date', 'max'), ok=('ok', lambda x: (x == True).sum())))
for c, g in d.groupby('company'):                                             # year-to-date: last year's column against last year's notice; and rising within a year
    g = g.assign(q=pd.PeriodIndex(pd.to_datetime(g.date), freq='M') - 1).drop_duplicates('q', keep='last').set_index('q')
    for q in g.index:
        if q - 12 in g.index and g.ytd_py.get(q) == g.ytd_py.get(q) and g.ytd_py[q] != g.ytd[q - 12]: print(c, q, 'year-ago column', g.ytd_py[q], 'printed then', g.ytd[q - 12], f'{(g.ytd_py[q] / g.ytd[q - 12] - 1) * 100:+.2f}%')
        if q.month > 3 and q - 3 in g.index and g.ytd[q] <= g.ytd[q - 3]: print('FALLS', c, q)
    miss = [str(m) for m in pd.period_range(g.index.min(), g.index.max(), freq='M') if m.month % 3 == 0 and m not in g.index]; print(c, len(g), 'missing', miss)
