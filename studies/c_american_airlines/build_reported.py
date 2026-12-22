"""reported.csv: American's average fuel price per gallon as first printed (results releases on disk from the US airlines test),
and industry_monthly.csv: BTS all-carrier fuel cost and gallons by month. No web requests."""
import csv, glob, html, os, re, pathlib
H = pathlib.Path(__file__).resolve().parent
def text(f):
    t = html.unescape(re.sub(r'<[^>]+>', ' ', open(f, encoding='utf8', errors='replace').read()))
    return re.sub(r'[\s\xa0]+', ' ', t)
rows = {}
for f in sorted(glob.glob(str(H.parent / 'f_airlines_us/data/sec/AAL/*_a8kerexhibit991q*.htm'))):
    b = os.path.basename(f); date = b[:10]; q, y = re.search(r'991q(\d)-(\d\d)', b).groups(); y = 2000 + int(y)
    m = re.search(r'Average aircraft fuel price including related taxes \(dollars per gallon\) (\d\.\d\d) (\d\.\d\d)', text(f))
    acc = b[11:31]
    rows[(y, int(q))] = dict(quarter=f'{y}Q{q}', value=m.group(1), year_ago_printed=m.group(2), release_date=date,
        source_url=f'https://www.sec.gov/Archives/edgar/data/6201/{acc.replace("-", "")}/{b[32:]}', note='first print, results release exhibit 99.1')
out = [rows[k] for k in sorted(rows)]
with open(H / 'reported.csv', 'w', newline='', encoding='utf8') as g:
    w = csv.DictWriter(g, list(out[0])); w.writeheader(); w.writerows(out)
bad = [(r['quarter'], r['year_ago_printed'], rows[(int(r['quarter'][:4]) - 1, int(r['quarter'][5]))]['value']) for r in out
       if (int(r['quarter'][:4]) - 1, int(r['quarter'][5])) in rows and rows[(int(r['quarter'][:4]) - 1, int(r['quarter'][5]))]['value'] != r['year_ago_printed']]
print(len(out), out[0]['quarter'], out[-1]['quarter'], 'restated comparatives:', bad)
M = ['January','February','March','April','May','June','July','August','September','October','November','December']
s = (H / 'data/bts/fuel.html').read_text(encoding='utf8', errors='replace'); ind = []
for tr in re.findall(r'<TR.*?(?=<TR|</TABLE)', s, flags=re.S | re.I):
    c = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<T[DH][^>]*>(.*?)(?=<T[DH]|</TR|$)', tr, flags=re.S | re.I)]
    if len(c) >= 11 and c[1] in M and re.fullmatch(r'\d{4}', c[0]):
        v = [x.replace(',', '').replace('$', '') for x in c[2:11]]; ind.append([f'{c[0]}-{M.index(c[1])+1:02d}', v[6], v[7], v[8]])
with open(H / 'industry_monthly.csv', 'w', newline='', encoding='utf8') as g:
    w = csv.writer(g); w.writerow(['month', 'gal_m', 'cost_m', 'ppg']); w.writerows(ind)
print(len(ind), ind[0], ind[-1])
