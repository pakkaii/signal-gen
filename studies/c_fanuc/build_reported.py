"""Builds reported.csv from the two independent Quartr readings (extraction/fanuc_A.csv and fanuc_B.csv) of Fanuc's
'Consolidated Orders by Division' slide: FA and Robomachine orders received per calendar quarter (billion yen),
as first printed in that quarter's own results deck, dated to the date printed on the deck.

Step 1 compares the two readings field by field (results date, FA, Robomachine, first-print flag, Quartr document id,
page) and writes every disagreement to extraction/disagreements.csv (quarter, field, A, B, chosen, reason).
Step 2 writes reported.csv with a Quartr link for every value: the document link (from reading A) and the page link
(from reading B; reading A gives the same page link in its note).

Later restatements are kept beside the first prints (columns *_restated), each with the deck that printed it:
  - 29 Jul 2021 deck (correction for an error in a European subsidiary's past orders): 2020Q2-2021Q1;
  - 31 Oct 2023 deck (total orders for Apr-Jun 2023 had been 1 billion yen too high): 2023Q2 Robomachine 27.4 -> 26.4,
    FA unchanged.
Both readings report these restatements with the same figures (checked below against each reading's notes).
Fiscal labels are converted to calendar quarters: Fanuc's year runs April-March, so FY 1Q = calendar Q2 of the same
year, and from Oct 2023 a label such as '2023Q2' is still a fiscal quarter (Jul-Sep 2023 = calendar 2023Q3)."""
import pathlib, sys
import pandas as pd

H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf-8')
A = pd.read_csv(H/'extraction'/'fanuc_A.csv', dtype={'doc_id': str, 'page': str})
B = pd.read_csv(H/'extraction'/'fanuc_B.csv', dtype={'doc_id': str, 'page': str})

assert A.quarter.is_unique and B.quarter.is_unique
qa, qb = set(A.quarter), set(B.quarter)
dis = []
for q in sorted(qa ^ qb):
    dis.append(dict(quarter=q, field='row', A='present' if q in qa else 'absent', B='present' if q in qb else 'absent',
                    chosen='', reason='quarter in one reading only'))
M = A.merge(B, on='quarter', suffixes=('_A', '_B'))
FIELDS = ['results_date', 'fa_orders', 'robomachine_orders', 'first_print', 'doc_id', 'page']
for r in M.itertuples():
    for f in FIELDS:
        a, b = getattr(r, f + '_A'), getattr(r, f + '_B')
        same = (abs(float(a) - float(b)) < 1e-9) if f in ('fa_orders', 'robomachine_orders') else (str(a) == str(b))
        if not same:
            dis.append(dict(quarter=r.quarter, field=f, A=a, B=b, chosen='', reason='TO RESOLVE: re-read the deck in Quartr'))
pd.DataFrame(dis, columns=['quarter', 'field', 'A', 'B', 'chosen', 'reason']).to_csv(H/'extraction'/'disagreements.csv', index=False)
print(f'Compared {len(M)} quarters x {len(FIELDS)} fields: {len(dis)} disagreements (extraction/disagreements.csv).')
if dis:
    print(pd.DataFrame(dis).to_string(index=False)); sys.exit('Resolve the disagreements first.')

# restatements printed in later decks (both readings give them; checked against both readings' notes)
D2021 = ('2021-07-29', 'https://web.quartr.com/m/documents/1768143', 'https://web.quartr.com/m/sources/s81885313509')
D2023 = ('2023-10-31', 'https://web.quartr.com/m/documents/266212', 'https://web.quartr.com/m/sources/s58569181601')
RESTATED = {'2020Q2': (31.9, 16.3, D2021), '2020Q3': (32.4, 24.7, D2021), '2020Q4': (49.0, 36.7, D2021),
            '2021Q1': (67.4, 48.1, D2021), '2023Q2': (39.3, 26.4, D2023)}
for q, (fa, rm, _) in RESTATED.items():
    for name, X in (('A', A), ('B', B)):
        note = X.set_index('quarter').loc[q, 'note']
        assert f'{rm}' in note and (q == '2023Q2' or f'{fa}' in note), (name, q, note)

# decks where Quartr's text for the linked orders slide lacks the bar values (both readings' notes say so); the values
# are in Quartr's text of the page before it (page numbers from reading A's notes; links supplied at review)
TEXT_PAGE = {'266212': (7, 'https://web.quartr.com/m/sources/s52284964675'),
             '1826476': (8, 'https://web.quartr.com/m/sources/s65079305887'),
             '2666478': (9, 'https://web.quartr.com/m/sources/s44821660589'),
             '3940887': (8, 'https://web.quartr.com/m/sources/s46800292892')}
rows = []
for r in M.itertuples():
    fa_r, rm_r, (rdate, rdoc, rpage) = RESTATED.get(r.quarter, (None, None, (None, None, None)))
    note = []
    if r.first_print_A == 'no':
        note.append('not a first print: comparative column of the first deck in Quartr (25 Jul 2018)')
    if r.quarter in RESTATED:
        note.append(f'restated in the {rdate} deck')
    if r.quarter == '2024Q1':
        note.append('deck pages dated 24 Apr 2024, Quartr event date 25 Apr 2024: release day unverified (deck date used)')
    if r.doc_id_A in TEXT_PAGE:
        pg, url = TEXT_PAGE[r.doc_id_A]
        note.append(f"Quartr's text for the orders slide lacks the bar values; they are in its text of page {pg}: {url} "
                    '(text-page link added at review, not re-opened: unverified)')
    rows.append(dict(quarter=r.quarter, results_date=r.results_date_A, fa_orders=r.fa_orders_A,
                     robomachine_orders=r.robomachine_orders_A, first_print=r.first_print_A,
                     source_document=r.url_A, source_page=r.url_B, slide_page=r.page_A,
                     fa_restated=fa_r, robomachine_restated=rm_r, restated_date=rdate, restated_document=rdoc,
                     restated_page=rpage, note='; '.join(note)))
d = pd.DataFrame(rows).sort_values('quarter')
d.to_csv(H/'reported.csv', index=False)
print(d[['quarter', 'results_date', 'fa_orders', 'robomachine_orders', 'first_print', 'fa_restated',
         'robomachine_restated', 'restated_date']].to_string(index=False))
