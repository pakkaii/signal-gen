"""Builds reported.csv from the two independent Quartr extractions (extraction/tokyo_electron_A.csv and _B.csv).

Tokyo Electron (TEL) prints net sales only as running totals for the fiscal year (April-March); the quarterly figure is this release's
running total minus the previous release's, both as first published (the extractors found no restatement anywhere). Calendar labels:
2026Q3 = Jul-Sep 2026 = Q2 of TEL's fiscal year to March 2027.

Every field of the two files is compared; each disagreement is written to extraction/disagreements.csv with the value chosen after
re-reading the source in Quartr. Only one field differed (the source link of the 2014Q1 row: A lists both documents the value comes from,
B one); the FY2014 total was re-read (doc 4918390 p1: 612,170) and A's two links are kept.

Booking basis: rows up to 2021Q1 are on the acceptance basis (sales booked after set-up at the customer), rows from 2021Q2 on the delivery
basis (ASBJ No. 29 from April 2021; earlier years not restated).

2014Q1 (Jan-Mar 2014): its own release (FY2014 results, about late April 2014) is not in Quartr; the value is FY2014 minus 9M FY2014 as
reprinted a year later (unchanged comparatives), and includes the electronic-components business that left the group from April 2014.
Its results date is assumed 2014-04-30 (unverified) so that it can serve as a year-ago figure (it is used only in the acceptance-era view)."""
import pathlib, sys
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf-8')
A = pd.read_csv(H/'extraction'/'tokyo_electron_A.csv', dtype=str).set_index('quarter')
B = pd.read_csv(H/'extraction'/'tokyo_electron_B.csv', dtype=str).set_index('quarter')
assert list(A.index) == list(B.index)
FIELDS = ['results_date', 'net_sales_m', 'derived_from_cumulative', 'h1_forecast_m', 'fy_forecast_m', 'doc_id', 'url']
DECIDED = {('2014Q1', 'url'): (A.loc['2014Q1', 'url'],
           'Both files use the same two documents (doc 4918390, Q4 FY2015 report, p1 prints FY2014 612,170, re-read 22 Dec 2026: '
           'https://web.quartr.com/m/sources/s78060584480; doc 4918392, Q3 FY2015 report, prints 9M FY2014 392,900); A lists both links, B only the first. A kept.')}
dis = []
for q in A.index:
    for c in FIELDS:
        a, b = A.loc[q, c], B.loc[q, c]
        if (pd.isna(a) and pd.isna(b)) or a == b: continue
        if (q, c) not in DECIDED: sys.exit(f'undecided disagreement {q} {c}: {a} | {b}')
        ch, why = DECIDED[(q, c)]; dis.append(dict(quarter=q, field=c, A=a, B=b, chosen=ch, reason=why))
pd.DataFrame(dis, columns=['quarter', 'field', 'A', 'B', 'chosen', 'reason']).to_csv(H/'extraction'/'disagreements.csv', index=False)
print(f'{len(dis)} disagreement(s) between A and B; see extraction/disagreements.csv')

R = A.copy()
for q, c in DECIDED: R.loc[q, c] = DECIDED[(q, c)][0]
R['basis'] = ['acceptance' if q <= '2021Q1' else 'delivery' for q in R.index]
R['date_note'] = ''
R.loc['2014Q1', 'results_date'] = '2014-04-30'
R.loc['2014Q1', 'date_note'] = 'assumed (unverified): FY2014 results release, not in Quartr; value as reprinted a year later; includes the electronic-components business deconsolidated from April 2014'
for q in ('2014Q2', '2014Q3', '2015Q2'):
    R.loc[q, 'date_note'] = 'report carries no date; date of the results meeting given in the report and Quartr event date (unverified)'
R.loc['2021Q3', 'date_note'] = 'printed date 12 Nov 2021 used (Quartr event date 21 Nov 2021)'
R.loc['2015Q3', 'date_note'] = 'FY forecast 666,000 as read by both extractors from the Oct 2015 report text; the Jan 2016 report and slides say the Oct 2015 forecast was 660,000 (unverified, not used: no Q2/Q4 guidance comparison depends on it)'
out = R.reset_index()[['quarter', 'results_date', 'net_sales_m', 'derived_from_cumulative', 'h1_forecast_m', 'fy_forecast_m', 'basis', 'doc_id', 'url', 'date_note', 'note']]
out = out.rename(columns={'url': 'source', 'note': 'extractor_note'})
out.to_csv(H/'reported.csv', index=False)
print(out[['quarter', 'results_date', 'net_sales_m', 'h1_forecast_m', 'fy_forecast_m', 'basis']].to_string(index=False))
