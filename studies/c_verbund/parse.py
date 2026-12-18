"""Reads Verbund's hydropower generation (GWh) from the 'Group electricity supply' table of each interim and annual report in data/reports,
as first announced, and the prior-year figure printed beside it (to check restatements). Writes reported.csv with single quarters."""
import sys, re, glob, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent/'f_korea_exporters')); import pdftext
num = lambda s: float(s.replace(',', ''))
R = []; bad = []
for p in sorted(glob.glob(str(H/'data/reports/*.pdf'))):
    n = pathlib.Path(p).name; date = n[:10]; y = int(date[:4])
    z = re.sub(r'\s+', ' ', ' '.join(pdftext.extract(p))).replace('–', '-')
    m = re.search(r'(?i)Group electricity supply \| \| \| GWh \| \| ([^|]+?) \| ([^|]+?) \| Change \| Hydropower ?\d? \| ([\d,]+) \| ([\d,]+) \|', z)
    if not m:
        m2 = re.search(r'(?i)Hydropower ?\d? \| ([\d,]{4,}) \| ([\d,]{4,}) \|', z); bad.append((n, m2.group(0) if m2 else z[:0])); continue
    if 'Annual' in n: per = f'{y-1}FY'
    else:
        k = re.search(r'quarters?_1(?:_(\d))?_(\d{4})', n, re.I); per = f"{k.group(2)}{'Q1' if not k.group(1) else ('H1' if k.group(1) == '2' else '9M')}"
    R.append(dict(period=per, release_date=date, hydro_gwh=num(m.group(4)), prior_year_gwh=num(m.group(3)), labels=f'{m.group(1)} / {m.group(2)}', file=n))
d = pd.DataFrame(R).sort_values(['period', 'release_date']).drop_duplicates('period', keep='first').set_index('period')
q = []
for yr in range(2014, 2027):
    g = lambda k: d.loc[f'{yr}{k}'] if f'{yr}{k}' in d.index else None
    seq = [('Q1', None), ('H1', 'Q1'), ('9M', 'H1'), ('FY', '9M')]
    for i, (k, prev) in enumerate(seq):
        a = g(k)
        if a is None: continue
        b = g(prev) if prev else None
        if prev and b is None: continue
        v = a.hydro_gwh - (b.hydro_gwh if b is not None else 0)
        q.append(dict(quarter=f'{yr}Q{i+1}', hydro_gwh=v, release_date=a.release_date, running_total=a.hydro_gwh, source=a.file))
out = pd.DataFrame(q)
if __name__ == '__main__':
    out.to_csv(H/'reported.csv', index=False); d.to_csv(H/'reported_running_totals.csv')
    print(d[['release_date', 'hydro_gwh', 'prior_year_gwh', 'labels']].to_string()); print('unread', bad)
    # restatements: the prior-year figure printed a year later against the first announcement
    for per in d.index:
        nxt = f'{int(per[:4])+1}{per[4:]}'
        if nxt in d.index and abs(d.prior_year_gwh[nxt]/d.hydro_gwh[per]-1) > 0.001: print('restated', per, d.hydro_gwh[per], '->', d.prior_year_gwh[nxt])
    print(len(out), 'quarters', out.quarter.min(), out.quarter.max())
