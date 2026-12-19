"""Builds halves.csv, months.csv and guidance.csv for score.py from the two independent extractions in extraction/A and
extraction/B (which agree on every figure both give) plus the interim reports read from Wayback Machine copies of
maltairport.com (data/interim/), because MIA's stock-exchange notices for H1 2008-2018 gave no revenue figure.

Half-year revenue: H1 as first published; H2 = full-year revenue (first published) - H1. Each half dated to the announcement
that completes it. H1 2013 and H1 2016 are the prior-year comparatives printed a year later (the original reports are
missing or cut off in the archive); they are dated to their original release, and flagged."""
import pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
A = pd.read_csv(H/'extraction/A/halves.csv')
INTERIM = {  # half: (revenue EUR m, published, source, note)
    '2013H1': (25.162579, '2013-08-07', 'interim report 2014 (Wayback copy), comparative', 'value printed a year later as the comparative; first print not available'),
    '2014H1': (28.058897, '2014-07-31', 'interim report 2014 (Wayback copy)', ''),
    '2015H1': (29.877472, '2015-07-29', 'interim report 2015 (Wayback copy)', ''),
    '2016H1': (31.413960, '2016-08-17', 'interim report 2017 (Wayback copy, scanned), comparative', 'value printed a year later as the comparative; the 2016 report copy is cut off'),
    '2017H1': (36.656074, '2017-07-26', 'interim report 2017 (Wayback copy, scanned)', ''),
    '2018H1': (40.865999, '2018-07-25', 'interim report 2018 (Wayback copy)', ''),
}
rows = []
for y in range(2009, 2027):
    h1 = A[A.half == f'{y}H1']; fy = A[A.half == f'{y}FY']
    if f'{y}H1' in INTERIM:
        v, p, s, n = INTERIM[f'{y}H1']
    elif len(h1) and pd.notna(h1.revenue_eur_m.iloc[0]):
        v, p, s, n = h1.revenue_eur_m.iloc[0], h1.published.iloc[0], h1.source.iloc[0], ''
    else:
        v = None
    if v is not None:
        rows.append(dict(half=f'{y}H1', revenue_eur_m=round(v, 6), published=p, source=s, note=n))
        if len(fy) and pd.notna(fy.revenue_eur_m.iloc[0]):
            rows.append(dict(half=f'{y}H2', revenue_eur_m=round(fy.revenue_eur_m.iloc[0]-v, 6), published=fy.published.iloc[0],
                             source=f'{fy.source.iloc[0]} full year {fy.revenue_eur_m.iloc[0]} less H1', note=n and 'H1 ' + n))
pd.DataFrame(rows).to_csv(H/'halves.csv', index=False)
pd.read_csv(H/'extraction/A/months.csv').to_csv(H/'months.csv', index=False)
pd.read_csv(H/'extraction/B/guidance.csv')[['published', 'year', 'fy_revenue_eur_m', 'source', 'type', 'quote']].to_csv(H/'guidance.csv', index=False)
print(pd.DataFrame(rows)[['half', 'revenue_eur_m', 'published', 'note']].to_string(index=False))

# Half-year passengers as knowable the day after the sixth month's notice: two independent builds (extraction/halfpax_A.csv,
# halfpax_B.csv) agree on 29 of 32 halves; the other three differ by at most 560 passengers (0.02%). Build A is used.
# 2026H1: April 2026 was printed only as "approximately 1.02 million"; 1,020,000 is used (flagged; 2026H1 is a seen half).
hp = pd.read_csv(H/'extraction/halfpax_A.csv')
i = hp.index[hp.half == '2026H1'][0]
hp.loc[i, 'pax'] = 594889 + 658328 + 815947 + 1020000 + 1080781 + 1079703   # Jan, Feb, Mar printed; Apr ~1.02m; May 927,709 x 1.165; Jun printed
hp.loc[i, 'method'] = 'implied'; hp.loc[i, 'exact'] = 'no'
hp[['half', 'pax', 'sixth_notice', 'sixth_date', 'method', 'exact']].to_csv(H/'halfpax.csv', index=False)
