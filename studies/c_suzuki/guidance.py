"""Suzuki's full-year sales forecast printed with the April-December results (newest before the January-March quarter's forecast date) -> data/guidance.csv, billion yen."""
import csv, pathlib, re, sys
import pdfplumber
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import split
w = csv.writer(open(H / 'data/guidance.csv', 'w', newline='', encoding='utf-8')); w.writerow(['fy', 'full_year_forecast', 'date', 'line'])
for f in sorted((H / 'data/fin').glob('20*_financial_reference_*q.pdf')):
    y, k = f.name[:4], f.name[-6]; best = None; date = ''
    with pdfplumber.open(f) as d:
        for p in d.pages:
            t = p.extract_text() or ''; m = re.search(r'\b(\d{1,2} [A-Z][a-z]+ 20\d\d|[A-Z][a-z]+ \d{1,2}, 20\d\d)', t); date = date or (m[1] if m else '')
            if not re.search('[Ff]ull-year forecast|FY20\d\d [Ff]orecast|Forecast', t): continue
            for _, g in split.lines(p):
                x = ' '.join(z['text'] for z in g)
                if re.match(r'(Net [Ss]ales|Revenue)\b', x):
                    v = [float(a.replace(',', '')) for a in re.findall(r'(?<![+\-\d.,])\d[\d,]*,\d00\.0', x)]
                    if v: best = best or (v[0], x[:120])
    print(y, k, date, best)
    if k == '3' and best: w.writerow([y, best[0], date, best[1]])
