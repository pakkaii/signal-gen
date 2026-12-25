"""Reads the saved year pages of www.travelskyir.com (html/ir_operation.php?year=Y) and lists each monthly notice: title and date. Titles and dates only: the PDFs were not requested."""
import csv, html, pathlib, re, sys
sys.stdout.reconfigure(encoding='utf-8'); D = pathlib.Path(__file__).resolve().parent / 'data'; R = {}
for f in sorted(D.glob('op_*.html')):
    t = f.read_text(encoding='utf-8', errors='replace')
    for d, u, n in re.findall(r"<span class='date'>([^<]*)</span></td>\s*<td[^>]*><a href='([^']*)'[^>]*>([^<]*)</a>", t): R[u] = (d.strip(), html.unescape(n).strip(), f.name)
import datetime as dt
L = sorted((dt.datetime.strptime(d, '%d %b %Y').date(), n, u, p) for u, (d, n, p) in R.items())
with open('notice_dates.csv', 'w', newline='', encoding='utf-8') as h: w = csv.writer(h); w.writerow(['date', 'title', 'link_not_opened', 'page']); w.writerows(L)
print(len(L)); [print(d, n, u.rsplit('/', 1)[1]) for d, n, u, p in L]
