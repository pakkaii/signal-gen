"""Reads Suburban Propane's retail propane gallons for each fiscal quarter from its results releases (data/pr_*.htm), as first
announced, plus the prior-year figure printed beside it, and the quarter's end date. Writes reported.csv."""
import re, html, glob, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
QN = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4}
R = []; bad = []
for p in sorted(glob.glob(str(H/'data/pr_*.htm'))):
    date = pathlib.Path(p).stem[3:]; t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', open(p, encoding='utf-8', errors='replace').read())))
    t = t.replace('’', "'")
    ends = re.findall(r'(?i)(?:three|thirteen|fourteen) months ended ([A-Z][a-z]+ \d{1,2}, \d{4})', t) + re.findall(r'(?i)quarter ended ([A-Z][a-z]+ \d{1,2}, \d{4})', t)
    m = re.search(r'(?i)Retail propane gallons sold (?:in|for) the (first|second|third|fourth) quarter of (?:fiscal )?(\d{4})(.{0,260})', t)
    if not m:     # other wording: 'sold of 63.2 million gallons in the fourth quarter of fiscal 2017' / 'sold were 60.8 million gallons for the fourth quarter of fiscal 2019'
        m2 = re.search(r'(?i)Retail propane gallons sold (?:of|were) ([\d.]+) million gallons (?:in|for) the (first|second|third|fourth) quarter of (?:fiscal )?(\d{4})(.{0,200})', t)
        if m2:
            m = re.search(r'(?i)(first|second|third|fourth) quarter of (?:fiscal )?(\d{4})(.{0,260})', f"{m2.group(2)} quarter of fiscal {m2.group(3)} of {m2.group(1)} million gallons {m2.group(4)}")
    if not m:
        m4 = re.search(r'(?i)Retail propane gallons sold (?:in|for) (?:fiscal )?(\d{4})', t); bad.append((date, 'fiscal year release' if m4 else t[:0])); continue
    q, fy, rest = QN[m.group(1).lower()], int(m.group(2)), m.group(3)
    mv = re.search(r'(?:\bto|\bof|\bwere) ([\d.]+) million', rest)          # 'to 83.2 million', 'of 118.6 million gallons', 'were 169.7 million', 'amounted to 54.6 million'
    v = float(mv.group(1)) if mv else None
    pc = None if re.search(r'(?i)(in line with|\bflat\b|unchanged)', rest[:120]) else re.search(r'([\d.]+)%', rest); seg = rest[:pc.start()] if pc else rest
    if pc: ch = float(pc.group(1))*(-1 if re.search(r'(?i)decrease|lower|declin|down', seg+rest[pc.end():pc.end()+12]) else 1)
    elif re.search(r'(?i)\bflat\b|in line with|unchanged', rest): ch = 0.0
    else: ch = None
    prior = v/(1+ch/100) if (v is not None and ch is not None) else None
    end = pd.Timestamp(ends[0]) if ends else None
    R.append(dict(fiscal_quarter=f'{fy}Q{q}', release_date=date, gallons=v, printed_change_pct=ch, prior_year_gallons=round(prior, 2) if prior else None, period_end=end, period_start=end-pd.Timedelta(days=90) if end is not None else None, text=m.group(0)[:230]))
d = pd.DataFrame(R).sort_values(['fiscal_quarter', 'release_date']).drop_duplicates('fiscal_quarter', keep='first')
# the year before the first release: prior-year figures printed in the first releases (base only, never scored)
first = d[d.fiscal_quarter < '2010']
extra = [dict(fiscal_quarter=f"{int(r.fiscal_quarter[:4])-1}{r.fiscal_quarter[4:]}", release_date=str(pd.Timestamp(r.release_date)-pd.Timedelta(days=364))[:10], gallons=r.prior_year_gallons,
              prior_year_gallons=None, period_end=r.period_end-pd.Timedelta(days=364), period_start=r.period_start-pd.Timedelta(days=364), text='prior-year column of '+r.release_date+' (release date estimated)') for r in first.itertuples()
         if f"{int(r.fiscal_quarter[:4])-1}{r.fiscal_quarter[4:]}" not in set(d.fiscal_quarter)]
d = pd.concat([d, pd.DataFrame(extra)]).sort_values('fiscal_quarter')
if __name__ == '__main__':
    d.drop(columns='text').to_csv(H/'reported.csv', index=False)
    print(d[['fiscal_quarter', 'release_date', 'period_end', 'gallons', 'prior_year_gallons']].to_string()); print('not a quarterly release / unread:', bad)
    s = d.set_index('fiscal_quarter')
    for k in s.index:
        b = f'{int(k[:4])-1}{k[4:]}'
        if b in s.index and pd.notna(s.prior_year_gallons[k]) and abs(s.prior_year_gallons[k]/s.gallons[b]-1) > 0.006: print('restated or misread', k, 'prior shown', s.prior_year_gallons[k], 'first announced', s.gallons[b])
