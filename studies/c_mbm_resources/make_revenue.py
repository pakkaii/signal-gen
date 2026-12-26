"""Reads the revenue columns of the company's quarterly reports. Writes data/lines.csv (every line used) and revenue.csv (first prints)."""
import csv, pathlib, re, sys
import pandas as pd, pdfplumber
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
files = {}
for f in sorted((D / 'old').glob('*.pdf')): files.setdefault(f.name[:6], f)                       # first (not amended) version
for f in (D / 'reports').glob('*.pdf'): s = f.stem[-8:]; files[f'{s[:4]}Q{int(s[4:6])//3}'] = f
dates = {}
for y, u, x in csv.reader(open(D / 'list/quarterly.csv', encoding='utf8')):
    m = re.search(r'^(\w{3} \d\d, \d{4}).*Ended (\d+)/(\d+)/(\d{4})', x.replace('30 Jun 2019', '30/06/2019'))
    if m: k = f'{m[4]}Q{int(m[3])//3}'; t = pd.Timestamp(m[1]); dates[k] = min(t, dates.get(k, t))
def nums(l, name):
    l = l[len(name):]; l = re.sub(r'(\d)\s+,', r'\1,', l); l = re.sub(r'(?<=\s)(\d) (\d{0,2},\d{3})', r'\1\2', l)
    return [int(n.replace(',', '')) for n in re.findall(r'(?<![\d.(])(\d{1,3}(?:,\d{3})+)(?![\d.])', l)][:2]
# Pages whose table rows are shifted in the text, read by eye from `pdftotext -layout`; the quarter's value is repeated in words in each report.
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_make_revenue_1.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
# First table shifted, later one reads well: year-ago column read by eye in the same way.
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_make_revenue_2.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
rows, log = [], []; Q = r'(\d{1,3}(?:,\d{3})+)'
for q, f in sorted(files.items()):
    with pdfplumber.open(f) as p: T = [(i + 1, l) for i, g in enumerate(p.pages) for l in (g.extract_text() or '').splitlines()]
    mot = [(i, l) for i, l in T if re.match(r'Motor [Tt]rading( and Assembly)?\s+[\d(]', l) and len(nums(l, 'Motor Trading')) == 2]
    rev = [(i, l) for i, l in T if re.match(r'Revenue (\d+ )?\d[\d ]*,\d{3}', l)]; g = nums(re.sub(r'^Revenue (\d{1,2} )?(?=\d)', 'Revenue ', rev[0][1]), 'Revenue')
    log += [[q, 'motor', i, l] for i, l in mot] + [[q, 'revenue', *rev[0]]]
    m = EYE.get(q) or (tuple(nums(mot[0][1], 'Motor Trading')) if mot else (None, None)); how = 'read by eye' if q in EYE else 'first line'
    # when only the comparison with the quarter before was readable, its second figure is not the year-ago one
    if q not in EYE and q >= '2025Q3': m = (nums(mot[-1][1], 'Motor Trading')[0], None); how = 'last line'
    rows.append(dict(quarter=q, results_date=dates.get(q), motor=m[0], motor_yearago=m[1], motor_prev=nums(mot[-1][1], 'Motor Trading')[1] if len(mot) > 1 or q >= '2025Q3' else None, group=g[0], group_yearago=g[1], file=f.name, how=how))
R = pd.DataFrame(rows).set_index('quarter')
for q, v in YAGO.items(): R.loc[q, 'motor_yearago'] = v
# The first two reports print no segment table by quarter: comparison column of the report a year later (and of the next one for 2012Q1).
R.loc['2011Q4', ['motor', 'how']] = [R.motor_yearago['2012Q4'], 'report of 2012Q4']; R.loc['2011Q4', 'results_date'] = R.results_date['2012Q4']
R.loc['2012Q1', ['motor', 'how']] = [R.motor_prev['2012Q2'], 'report of 2012Q2']; assert R.motor_prev['2012Q2'] == R.motor_yearago['2013Q1']; R.loc['2012Q1', 'results_date'] = R.results_date['2012Q2']
pd.DataFrame(log, columns=['quarter', 'kind', 'page', 'line']).to_csv(D / 'lines.csv', index=False)
assert R.results_date.notna().all() and R.motor.notna().all() and R.group.notna().all()
print(R.drop(columns='file').to_string())
for c in ('motor', 'group'):
    for q in R.index:
        p = pd.Period(q, 'Q')
        for k, col in ((p + 1, '_prev'), (p + 4, '_yearago')):
            if c + col in R and str(k) in R.index and pd.notna(R[c + col][str(k)]) and abs(R[c + col][str(k)] / R[c][q] - 1) > .005: print(f'{c} {q}: first print {R[c][q]:.0f}, in the report of {k} {R[c + col][str(k)]:.0f} ({(R[c + col][str(k)] / R[c][q] - 1):+.1%})')
R['share'] = R.motor / R.group; print('motor share of group revenue by year:', R.groupby(R.index.str[:4]).share.mean().round(3).to_dict())
R[['results_date', 'motor', 'motor_yearago', 'group', 'group_yearago', 'file', 'how']].to_csv(H / 'revenue.csv')
