"""Monthly notices -> data/units_rows.csv: one row per notice and maker, SALES columns only (month, year to date, year-to-date a year ago).
Read from the ruled tables in the PDFs. Checks printed without any number of cars: the makers add up to the printed total, and printed yearly changes agree."""
import pathlib, re
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent
NAMES = [('Honda', r'Guangqi Honda|GAC Honda'), ('Toyota', 'Toyota'), ('Hangzhou', r'\(Hangzhou\)'), ('GACMotor', r'Group Motor Co|^GAC Motor Co|Passenger Vehicle Co\.?, ?Ltd\.? ?\(廣州汽車集團乘用車'), ('Aion', r'Aion'),
         ('FiatChrysler', r'Fiat'), ('Mitsubishi', 'Mitsubishi'), ('Gonow', 'Gonow'), ('HondaChina', r'Honda Automobile \(China\)'), ('Hino', 'Hino'), ('Bus', r'Autobus|BYD'), ('TotalVehicles', '^Total'), ('Motorcycle', 'Wuyang'), ('Others', '^Others'), ('Qijing', 'Qijing'), ('Commercial', 'New Energy Commercial')]
num = lambda s: 0. if re.fullmatch(r'[-–—]*', s) else float(s.replace(',', '').replace(' ', ''))
O = []; odd = []
for f in sorted((H / 'data/monthly').glob('*.pdf')):
    d = f.name[:8]; m = pd.Period(d[:6], freq='M') - 1; got = set()
    with pdfplumber.open(f) as p: T = [r for g in p.pages for t in g.extract_tables() for r in t]
    part = ''
    for r in T:
        r = [re.sub(r'\s+', ' ', c or '').strip() for c in r]
        if r[0]: part = r[0] if re.search('Unit$|^Type of prod', r[0]) or len([c for c in r[1:] if c]) >= 4 else part
        if re.search('Production Volume', ' '.join(r)): mode = 'maker' if 'Unit' in r[0] else 'type'; first = [c for c in r[1:] if c][0][:4]; continue
        v = r[1:]; k = len(v) // 2
        if mode != 'maker' or not r[0] or not re.search(r'\d|-', ' '.join(v)) or 'month' in ' '.join(v).lower(): continue
        c = next((n for n, x in NAMES if re.search(x, r[0], re.I)), None)
        if c is None or k not in (5, 6) or c in got: odd.append((d, r[0], len(v), c)); continue
        got.add(c); s = v[k:] if first == 'Prod' else v[:k]; i, j = (2, 3) if k == 5 else (3, 4)
        O.append(dict(notice=d, month=str(m), maker=c, name=r[0], cur=num(s[0]), ytd=num(s[i]), ytd_py=num(s[j]), pct=s[-1], first=first, k=k))
D = pd.DataFrame(O); D.to_csv(H / 'data/units_rows.csv', index=False)
if __name__ == '__main__':
    for x in odd: print('ODD', x)
    for d, g in D.groupby('notice'):
        g = g.set_index('maker'); parts = g.drop(index=[x for x in ('TotalVehicles', 'Motorcycle') if x in g.index]); ok = [abs(parts[c].sum() - g.loc['TotalVehicles', c]) <= 1 for c in ('cur', 'ytd', 'ytd_py')] if 'TotalVehicles' in g.index else 'no total printed'
        bad = [k for k, r in g.iterrows() if re.search(r'\d', r.pct) and r.ytd_py and abs((r.ytd / r.ytd_py - 1) * 100 - float(r.pct.replace('%', '').replace(',', '').replace(' ', ''))) > .02]
        print(d, g['first'].iloc[0], g.k.iloc[0], 'adds up' if ok == [True] * 3 else ok, 'pct wrong: ' + ','.join(bad) if bad else 'pct ok', ' '.join(parts.index))
    y = D.pivot_table(index='month', columns='maker', values='ytd'); p = D.pivot_table(index='month', columns='maker', values='ytd_py')
    for m in p.index:
        a = str(pd.Period(m, freq='M') - 12)
        if a in y.index: print(m, 'year-ago column restated (percent):', {c: round((p.loc[m, c] / y.loc[a, c] - 1) * 100, 2) for c in ('GACMotor', 'Aion', 'TotalVehicles') if c in p and p.loc[m, c] == p.loc[m, c] and y.loc[a].get(c, 0) > 0 and p.loc[m, c] != y.loc[a, c]})
