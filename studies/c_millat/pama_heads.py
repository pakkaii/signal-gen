"""HEAD requests for PAMA's monthly PDFs of quarter-end months (guessed names in the WordPress upload folder of the next
month) to read their Last-Modified date = posting date. Writes pama_posting.csv."""
import pathlib, sys, csv, calendar
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch
out = []
for y in range(2018, 2027):
    for m in (3, 6, 9, 12):
        if (y, m) > (2026, 9): break
        ny, nm = (y, m+1) if m < 12 else (y+1, 1)
        name = calendar.month_name[m]
        for fn in [f'Production-Sales-{name}-{y}.pdf', f'production-sales-{name.lower()}-{y}.pdf', f'Production-Sales-{name}-{y}-1.pdf']:
            u = f'https://pama.org.pk/wp-content/uploads/{ny}/{nm:02d}/{fn}'
            s, h, b = fetch(u, head=True)
            if s in (401, 403, 429): sys.exit('refused')
            if s == 200:
                lm = next((v for k, v in h.items() if k.lower() == 'last-modified'), '')
                out.append(dict(month=f'{y}-{m:02d}', url=u, last_modified=lm)); print(y, m, lm); break
        else:
            print(y, m, 'not found'); out.append(dict(month=f'{y}-{m:02d}', url='', last_modified=''))
csv.DictWriter(open(pathlib.Path(__file__).resolve().parent/'pama_posting.csv', 'w', newline=''), fieldnames=['month', 'url', 'last_modified']).writerows([{'month':'month','url':'url','last_modified':'last_modified'}]+out)
