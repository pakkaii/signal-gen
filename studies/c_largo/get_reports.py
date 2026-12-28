"""Downloads Largo's own reports from the list in data/catalogue.json. Usage: get_reports.py [2016Q3-financial ...]; no arguments = all.
Stops for good at the first refusal. Files stay in data/reports (not published)."""
import json, sys
from net import fetch, DATA
M = json.loads((DATA / 'catalogue.json').read_bytes())['data']['document_metas']
want = sys.argv[1:]
for d in sorted(M, key=lambda d: (d['file_year'], d['file_quarter'])):
    k = f"{d['file_year']}Q{d['file_quarter']}-{d['category_internal_name'].replace('financial_reports_and_filings_','')}"
    if want and k not in want: continue
    p = DATA / 'reports' / (k + '.pdf')
    if p.exists(): continue
    s, h, b = fetch(d['file_url'], p)
    print(k, s, len(b), b[:5], flush=True)
    if s != 200: sys.exit('stopped: answer ' + str(s))
