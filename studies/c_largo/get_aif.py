"""Largo: yearly information forms (AIF), used only for the dates of its early notices. List and files stay in data/."""
import json, sys
from net import fetch, DATA
CID = '68d5ec6c-bcab-4bff-ab8a-c4629c3c6092'
s, h, b = fetch(f'https://apicatalog.mziq.com/filemanager/company/{CID}/filter/categories/meta', DATA / 'catalogue_aif.json',
                post=json.dumps(dict(categoryInternalNames=['financial_reports_and_filings_annual_filings_aif'], language='en_US', published=True)).encode())
M = json.loads(b)['data']['document_metas']
for d in sorted(M, key=lambda d: d['file_year']):
    print(d['file_year'], d.get('file_quarter'), d['file_date'][:10], d.get('file_title') or d['file_name_original'], d['file_size'], flush=True)
    if d['file_year'] >= 2016:
        s, h, b = fetch(d['file_url'], DATA / 'reports' / f"{d['file_year']}-aif.pdf")
        print('  ', s, len(b), flush=True)
        if s != 200: sys.exit('stopped')
