"""Tegma: titles and dates behind its results page (no document is opened). Endpoint and category names come from the page's own source."""
import json, sys
from net import fetch, DATA
sys.stdout.reconfigure(encoding="utf-8")
CID = '280684e0-28e0-4165-99c5-8a10de86a40c'
s, h, b = fetch(f'https://apicatalog.mziq.com/filemanager/company/{CID}/filter/categories/meta', DATA / 'catalogue.json',
                post=json.dumps(dict(categoryInternalNames=['central-divulgacao-resultados'], language='pt_BR', published=True)).encode())
print(s, len(b))
if s != 200: sys.exit(b[:300])
for d in sorted(json.loads(b)['data']['document_metas'], key=lambda d: d['file_date']):
    print(d['file_date'][:10], d.get('file_year'), d.get('file_quarter'), '|', d.get('file_title') or d['file_name_original'], '|', (d.get('file_published_date') or d.get('created_at') or '')[:10])
