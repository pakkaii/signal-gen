"""Check after review: build_reported.py left out 2018Q3 and 2018Q4 because the FY2019 Q1 report is missing, but the FY2019 half-year
report (Half-Year-2018-2019.pdf, authorised 2019-02-25) prints the Oct-Dec 2018 quarter (41,547,229 thousand) and the half year
(76,446,801), so 2018Q4 is first-published and 2018Q3 = half year - Oct-Dec. Two datings: strict (both dated by the half-year report,
2019-02-25) and lenient (2018Q3 dated a year after 2017Q3's report, as if its missing Q1 report had come out then). Scores the frozen
form with score.py's own build() and score() on a temporary copy of the inputs; writes nothing in the study folder."""
import sys, pathlib, shutil, tempfile
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
R0 = pd.read_csv(H/'reported.csv')
q4, h1 = 41547.229, 76446.801
for name, d3 in (('strict', '2019-02-25'), ('lenient', '2018-10-27')):
    add = pd.DataFrame([dict(quarter='2018Q3', net_sales_pkr_m=round(h1-q4, 3), published=d3, source='Half-Year-2018-2019.pdf',
                             note='half year less the printed Oct-Dec 2018 quarter'),
                        dict(quarter='2018Q4', net_sales_pkr_m=q4, published='2019-02-25', source='Half-Year-2018-2019.pdf',
                             note='printed Oct-Dec 2018 quarter')])
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        pd.concat([R0, add]).sort_values('quarter').to_csv(t/'reported.csv', index=False)
        shutil.copy(H/'units_monthly.csv', t/'units_monthly.csv')
        S.H = t
        d = S.build()
    S.H = H
    L8 = d.dropna(subset=['form']).tail(8)
    print(f'== {name} dating (2018Q3 dated {d3})')
    for v, x in (('outside 2020-23', out(d)), ('outside, before the last 8', out(d[~d.quarter.isin(L8.quarter)])), ('last 8', L8)):
        s = S.score(x, 'form', 'S_last')
        print(f"  {v:28} {s['wins']}/{s['of']} ({s['wins']/s['of']:.0%}); miss {s['miss']}% v {s['hard_miss']}%")
    x = d[d.quarter.isin(['2018Q3', '2018Q4', '2019Q3', '2019Q4'])].copy()
    for c in ('form', 'S_last'):
        x[c + '%'] = ((x[c] - x.actual)/x.actual*100).round(1)
    print(x[['quarter', 'published', 'forecast_date', 'actual', 'form%', 'S_last%']].to_string(index=False))
