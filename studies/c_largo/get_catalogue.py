"""Largo: the file list behind its reports page. Saves data/catalogue.json (kept local). One POST.
Address, company id and category names come from the page's own source."""
import json
from net import fetch, DATA
CID = '68d5ec6c-bcab-4bff-ab8a-c4629c3c6092'
CATS = ['financial_reports_and_filings_' + c for c in ('financial', 'mda', 'press_release')]
s, h, b = fetch(f'https://apicatalog.mziq.com/filemanager/company/{CID}/filter/categories/meta', DATA / 'catalogue.json',
                post=json.dumps(dict(categoryInternalNames=CATS, language='en_US', published=True)).encode())
print(s, len(b))
for d in sorted(json.loads(b)['data']['document_metas'], key=lambda d: (d['file_year'], d['file_quarter'] or 0, d['category_internal_name'])):
    print(d.get('file_year'), d.get('file_quarter'), d['file_date'][:10], d['category_internal_name'][30:], '|', d.get('file_title') or d['file_name_original'], '|', d['file_size'], (d['file_url'] or '')[8:30])
