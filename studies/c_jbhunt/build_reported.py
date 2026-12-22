"""Builds reported.csv from the two independent Quartr extractions (extraction/jbhunt_A.csv and jbhunt_B.csv).
J.B. Hunt Intermodal (JBI) loads and JBI segment revenue (US$ thousands) per quarter, as first printed in the quarter's own
earnings release, dated to the release. Every value carries its Quartr link: the page links read by extractor B (one for the
segment revenue table, one for the operating statistics table) and the document link.

Field by field, A and B agree on all 43 quarters (date, loads, revenue, document). They disagree only on where four release
dates come from: A says the Business Wire versions (2022Q3, 2024Q3, 2024Q4, 2025Q1) print no date and took Quartr's event
time (unverified); B says the date is printed at the top. Page 1 of each was re-read in Quartr on 22 Dec 2026: the date is
printed in all four (links in DATE_CHECKED), and it is the same date both used. Written to extraction/disagreements.csv."""
import pathlib, re, sys
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf-8')
A = pd.read_csv(H/'extraction'/'jbhunt_A.csv', dtype=str).set_index('quarter')
B = pd.read_csv(H/'extraction'/'jbhunt_B.csv', dtype=str).set_index('quarter')
assert list(A.index) == list(B.index), 'quarter lists differ'

# Re-read in Quartr, 22 Dec 2026 (page 1 of each Business Wire release): the date printed at the top of the release.
DATE_CHECKED = {
    '2022Q3': ('2022-10-18', 'OCTOBER 18, 2022', 'https://web.quartr.com/m/sources/s53387387667'),
    '2024Q3': ('2024-10-15', 'October 15, 2024', 'https://web.quartr.com/m/sources/s76733644568'),
    '2024Q4': ('2025-01-16', 'January 16, 2025', 'https://web.quartr.com/m/sources/s84260539204'),
    '2025Q1': ('2025-04-15', 'APRIL 15, 2025', 'https://web.quartr.com/m/sources/s69938766512'),
}
DIS = []
for f in ('results_date', 'jbi_loads', 'jbi_revenue_k', 'doc_id', 'url'):
    for q in A.index:
        if A.loc[q, f] != B.loc[q, f]:
            DIS.append(dict(quarter=q, field=f, A=A.loc[q, f], B=B.loc[q, f], chosen='', reason='value disagreement: resolve before use'))
for q, (d, printed, link) in DATE_CHECKED.items():
    assert A.loc[q, 'results_date'] == B.loc[q, 'results_date'] == d
    DIS.append(dict(quarter=q, field='results_date (source)', A='no printed date; Quartr event time, unverified',
                    B='date printed at the top of the Business Wire release', chosen=d,
                    reason=f"re-read page 1 in Quartr: release prints '{printed}' ({link}); same date as both, now confirmed"))
pd.DataFrame(DIS, columns=['quarter', 'field', 'A', 'B', 'chosen', 'reason']).to_csv(H/'extraction'/'disagreements.csv', index=False)
assert not [x for x in DIS if x['chosen'] == ''], 'unresolved value disagreements'

FLAGS = {
    '2017Q3': 'release says hurricanes kept JBI from handling about 5,500 loads',
    '2019Q3': 'JBI operating income later cut by the BNSF arbitration charge; loads and revenue unchanged',
    '2020Q4': "dateline misprinted 'January 19, 2020'; 2021-01-19 used (Quartr event date)",
    '2022Q2': "dateline 19 Jul 2022; Quartr event time 01:08 UTC 19 Jul (evening of 18 Jul US); the release may have come out on 18 Jul (unverified)",
    '2022Q4': "dateline misprinted 'January 18, 2022'; 2023-01-18 used (Quartr event date)",
    '2025Q3': 'seen by the scout before the choices were frozen',
    '2026Q3': 'seen by the scout before the choices were frozen',
}
rows = []
for q in A.index:
    nb = B.loc[q, 'note']
    rv = re.search(r'Revenue:[^h]*(https://web\.quartr\.com/m/sources/s\d+)', nb)
    ld = re.search(r'loads:[^h]*(https://web\.quartr\.com/m/sources/s\d+)', nb)
    flag = [FLAGS[q]] if q in FLAGS else []
    if q >= '2025Q4': flag.append('not yet checked against the release a year later (not out)')
    if q in DATE_CHECKED: flag.append(f'Business Wire version; date printed at top ({DATE_CHECKED[q][2]})')
    rows.append(dict(quarter=q, results_date=A.loc[q, 'results_date'], jbi_loads=int(A.loc[q, 'jbi_loads']),
                     jbi_revenue_k=int(A.loc[q, 'jbi_revenue_k']), loads_source=ld.group(1) if ld else A.loc[q, 'url'],
                     revenue_source=rv.group(1) if rv else A.loc[q, 'url'], document=A.loc[q, 'url'], note='; '.join(flag)))
d = pd.DataFrame(rows).sort_values('quarter'); d.to_csv(H/'reported.csv', index=False)
print(f'{len(d)} quarters; value disagreements between A and B: {sum(1 for x in DIS if x["field"] in ("results_date", "jbi_loads", "jbi_revenue_k", "doc_id", "url"))}; '
      f'date-source disagreements resolved: {len(DATE_CHECKED)}')
print(d[['quarter', 'results_date', 'jbi_loads', 'jbi_revenue_k', 'note']].to_string(index=False))
