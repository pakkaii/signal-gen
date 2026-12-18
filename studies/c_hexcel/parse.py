"""Reads Hexcel's quarterly Commercial Aerospace sales (USD m) from each results release in data/, as first announced,
with the year-on-year change printed beside it (used to check restatements). Writes reported.csv."""
import re, html, glob, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; R = []; bad = []
for p in sorted(glob.glob(str(H/'data/pr_*.htm'))):
    date = pathlib.Path(p).stem[3:]; t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', open(p, encoding='utf-8', errors='replace').read())))
    m = re.search(r'Commercial Aerospace sales (?:for the (?:first|second|third|fourth) quarter (?:of 20\d\d )?)?of \$ ?([\d,.]+) (million|billion)(?: for the (first|second|third|fourth) quarter(?: of (20\d\d))?)? (increased|decreased|were|was)[^.]*?([\d.]+)%', t)
    if not m: bad.append(date); continue
    v = float(m.group(1).replace(',', ''))*(1000 if m.group(2) == 'billion' else 1)
    qn = re.search(r'(first|second|third|fourth) quarter (?:of )?(20\d\d)', t[max(0, m.start()-50):m.end()+250])
    rd = pd.Timestamp(date); q = (pd.Period(rd, 'Q')-1)
    ch = float(m.group(6))*(-1 if m.group(5) == 'decreased' else 1)
    R.append(dict(quarter=str(q), commercial_usd_m=v, release_date=date, printed_change_pct=ch, text=m.group(0)[:160]))
d = pd.DataFrame(R).sort_values(['quarter', 'release_date']).drop_duplicates('quarter', keep='first')
if __name__ == '__main__':
    d.drop(columns='text').to_csv(H/'reported.csv', index=False); print(d[['quarter', 'release_date', 'commercial_usd_m', 'printed_change_pct']].to_string()); print('unread', bad)
    s = d.set_index('quarter'); s.index = pd.PeriodIndex(s.index, freq='Q')
    for q in s.index:      # the year-ago value implied by the printed change against the figure first announced a year earlier
        if q-4 in s.index:
            imp = s.commercial_usd_m[q]/(1+s.printed_change_pct[q]/100)
            if abs(imp/s.commercial_usd_m[q-4]-1) > 0.006: print('differs', q, round(imp, 1), 'v first announced', s.commercial_usd_m[q-4])
