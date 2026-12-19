"""Builds reported.csv (quarterly net sales, PKR m, first published) from the two independent extractions of Millat's
reports (extraction/reports_A.csv and reports_B.csv agree on every figure; A is used). Unconsolidated accounts.
Q1 = the Q1 report; Q2 = half year - Q1; Q3 = nine months - half year; Q4 = full year - nine months, each as first
published, dated to the report that completes the quarter. FY2021's annual report is missing from the company site: its
figure is the comparative printed in the FY2022 report, dated 15 Sep 2021 (assumed; inside 2020-23)."""
import pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
A = pd.read_csv(H/'extraction/reports_A.csv')
cum = {(int(r.fy), r.period): (r.net_sales_cum_pkr_000/1000, r.published, r.file) for r in A.itertuples()}
fy22 = A[(A.fy == 2022) & (A.period == 'FY')].iloc[0]
cum[(2021, 'FY')] = (fy22.prior_cum_pkr_000/1000, '2021-09-15', 'FY2022 report comparative (FY2021 report missing; date assumed)')
rows = []
order = ['Q1', 'H1', '9M', 'FY']
for (fy, p), (v, pub, f) in sorted(cum.items()):
    i = order.index(p)
    if i == 0: q = v
    elif (fy, order[i-1]) in cum: q = v - cum[(fy, order[i-1])][0]
    else: continue
    y, n = (fy-1, 3+i) if i < 2 else (fy, i-1)
    note = ''
    if fy == 2025 and p == 'H1': note = 'includes 170.7m from restating Q1 for the MEL merger (printed Q2 column 19,497.5m)'
    if 'missing' in f: note = 'FY2021 from a comparative'
    rows.append(dict(quarter=f'{y}Q{n}', net_sales_pkr_m=round(q, 3), published=pub, source=f, note=note))
d = pd.DataFrame(rows).sort_values('quarter'); d.to_csv(H/'reported.csv', index=False)
print(d.to_string(index=False))
