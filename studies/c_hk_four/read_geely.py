"""Geely's notices -> data/geely_rows.csv: year-to-date vehicles: total, Lynk & Co and Livan (joint-venture brands), with the year-before column where printed.
From June 2022: the brand table (proved: the brands add up to the total). Before: the sentence with the half-year or yearly total; Lynk & Co summed from the monthly notices (data/lynk_months.json, read by eye, kept local)."""
import json, logging, pathlib, re, shutil, subprocess, sys
import pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); logging.disable(logging.WARNING)
from show import lines
J = H / 'data/lynk_months.json'; LM = json.load(open(J)) if J.exists() else {}
PT = shutil.which('pdftotext') or 'C:/Program Files/Git/mingw64/bin/pdftotext.exe'      # pdfplumber drops the digit 1 in three old notices
num = lambda s: 0. if s in '–-' else float(s.replace(',', '')); O = []
for f in sorted((H / 'data/geely/monthly').glob('*.pdf')):
    with pdfplumber.open(f) as p: T = [l for g in p.pages for l in lines(g)]
    d = f.name[:8]; m = pd.Period(d[:6], freq='M') - 1; r = dict(date=d, file=f.name, month=str(m)); b = {}
    for t in T:
        x = re.match(r'(Geely|ZEEKR|LYNK & CO|Livan|Total)(?:Note 1)? ((?:[\d,]+|–|-)(?: (?:-?[\d,]+|–|-|N/A)){4,5})$', t)
        if x and x[1] not in b: v = x[2].split(); b[x[1]] = (num(v[3]), num(v[4]))
    if 'Total' in b:
        r.update(how='table', total=b['Total'][0], total_py=b['Total'][1], lynk=b['LYNK & CO'][0], lynk_py=b['LYNK & CO'][1], livan=b.get('Livan', (0, 0))[0], livan_py=b.get('Livan', (0, 0))[1])
        r['ok'] = all(abs(sum(b[k][i] for k in b if k != 'Total') - b['Total'][i]) <= 1 for i in (0, 1))
    else:
        s = re.sub(r'\s+', ' ', subprocess.run([PT, '-layout', str(f), '-'], capture_output=True).stdout.decode('utf-8', 'replace')); x = re.findall(r'sales volume (?:of the Group )?(?:in the first half of|for(?: the year of)?|of the Group for) ?(?:20\d+)? was ([\d,]{7,9}) units', s) or re.findall(r'(?:For the full year of 20\d\d|For the year of 20\d\d|In 20\d\d), the total sales volume (?:of the Group )?was ([\d,]{7,9})', s)
        g = re.search(r'(up|down|increase of|decrease of) (?:approximately |about |around )?(\d+)%[^.]{0,40}(?:year-on-year|year- on-year|same period last year|from the year of|over the year ended)', s[s.find(x[0]):s.find(x[0]) + 200]) if x else None
        ks = [str(k) for k in pd.period_range(f'{m.year}-01', m, freq='M')]
        r.update(how='sentence', total=num(x[0]) if len(set(x)) == 1 else None, pct=(int(g[2]) * (1 if g[1] in ('up', 'increase of') else -1)) if g else None, lynk=0. if m.year < 2017 or str(m) == '2017-06' else sum(LM[k] for k in ks if k >= '2017-11') if all(k in LM for k in ks if k >= '2017-11') else None, livan=0.)
    O.append(r)
d = pd.DataFrame(O); t = dict(zip(d.month, d.total)); d['calc'] = [round((a / t.get(str(pd.Period(m, freq='M') - 12), float('nan')) - 1) * 100, 1) for a, m in zip(d.total, d.month)]
d.to_csv(H / 'data/geely_rows.csv', index=False); pd.set_option('display.width', 220); print(d.drop(columns=['file', 'date']).to_string())
