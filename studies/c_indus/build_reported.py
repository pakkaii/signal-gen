"""Builds reported.csv (Indus Motor quarterly net sales, PKR m, first published) from the two independent extractions of its 47
reports (extraction/reports_{A,B}_{old,new}.csv agree on every cumulative figure, comparative and date; A is used). Only one
(unconsolidated) set of accounts is printed. Q1 = the Q1 report; Q2 = half year - Q1; Q3 = nine months - half year; Q4 = full year
- nine months, each as first published, dated to the report that completes the quarter (the 'authorised for issue' date).
Missing reports (not on toyota-indus.com today; the Wayback Machine's 2020 copy of the results page links them but none was archived;
dps.psx.com.pk not used because its terms forbid robots):
  FY2020 Q1, 9M and FY: taken from the comparative column of the FY2021 Q1, 9M and annual reports, dated two years after the
  FY2018 report of the same period (the FY2019 report is missing too), flagged as assumed. The frozen rule says one year; two is
  the nearest available.
  FY2019 Q1, 9M and FY: no comparative available (the FY2020 reports are missing), so 2018Q3, 2018Q4, 2019Q1 and 2019Q2 are left out.
"""
import pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
A = pd.concat([pd.read_csv(H/f'extraction/reports_A_{p}.csv') for p in ('old', 'new')]).dropna(subset=['period'])
cum = {(int(r.fy), r.period): (r.net_sales_cum_pkr_000/1000, r.published, r.file, '') for r in A.itertuples()}
for p in ('Q1', '9M', 'FY'):
    r = A[(A.fy == 2021) & (A.period == p)].iloc[0]
    d18 = pd.Timestamp(A[(A.fy == 2018) & (A.period == p)].iloc[0].published)
    cum[(2020, p)] = (r.prior_cum_pkr_000/1000, (d18 + pd.DateOffset(years=2)).date().isoformat(), r.file,
                      f'FY2020 {p} report missing: comparative in the FY2021 {p} report; date assumed (FY2018 date + 2 years)')
rows, order = [], ['Q1', 'H1', '9M', 'FY']
for (fy, p), (v, pub, f, note) in sorted(cum.items()):
    i = order.index(p)
    if i == 0: q = v
    elif (fy, order[i-1]) in cum:
        q = v - cum[(fy, order[i-1])][0]
        note = note or cum[(fy, order[i-1])][3] and 'previous cumulative from a comparative (see the quarter before)'
    else: continue
    y, n = (fy-1, 3+i) if i < 2 else (fy, i-1)
    rows.append(dict(quarter=f'{y}Q{n}', net_sales_pkr_m=round(q, 3), published=pub, source=f, note=note))
d = pd.DataFrame(rows).sort_values('quarter'); d.to_csv(H/'reported.csv', index=False)
print(d.to_string(index=False))
