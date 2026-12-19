"""Builds reported.csv (MARA's monthly BTC produced and blocks won as first published) from the first of the two independent extractions
in data/extractions.json, which agree on all 54 months. Release times are the HTML <time> tags (US Eastern clock time)."""
import json, re, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
r = json.load(open(H/'data'/'extractions.json', encoding='utf-8')); rows = []
A, B = r[0]['months'], {m['month']: m for m in r[1]['months']}
for m in A:
    if m['month'] < '2021-04': continue
    assert (m['btc_produced'], m['blocks_won']) == (B[m['month']]['btc_produced'], B[m['month']]['blocks_won']), m['month']
    rel = re.search(r'\d{4}-\d\d-\d\dT[\d:]+', m['released'])
    rows.append(dict(month=m['month'], btc_produced=m['btc_produced'], blocks_won=m['blocks_won'], released=rel[0] if rel else '', source=m['file'].split()[0], notes=m['notes'][:200]))
pd.DataFrame(rows).to_csv(H/'reported.csv', index=False)
print(len(rows), 'months written')
