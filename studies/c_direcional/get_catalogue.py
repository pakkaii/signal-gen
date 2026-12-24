"""Direcional: the file list behind its results page (release, preview, notices). Saves data/catalogue.json. One POST per language.
Address and category names come from the page's own source. robots: api.mziq.com and apicatalog.mziq.com have none (404)."""
import json, sys
from net import fetch, DATA
CID = 'ada9bc2c-f7d0-4359-9eaf-851b679ab788'
CATS = ['central_de_resultados_release_de_resultados', 'central_de_resultados_previa_operacional', 'ultimas_noticias']
print('robots', fetch('https://apicatalog.mziq.com/robots.txt')[0])
for lang in ['pt_BR', 'en_US']:
    s, h, b = fetch(f'https://apicatalog.mziq.com/filemanager/company/{CID}/filter/categories/meta', DATA / f'catalogue_{lang}.json',
                    post=json.dumps(dict(categoryInternalNames=CATS, language=lang, published=True)).encode())
    print(lang, s, len(b))
    if s != 200: sys.exit(b[:300])
    m = json.loads(b)['data']['document_metas']
    print(len(m))
    for d in sorted(m, key=lambda d: d['file_date']):
        print(d['file_date'][:10], d.get('file_year'), d.get('file_quarter'), d['category_internal_name'][-25:], '|', d.get('file_title') or d['file_name_original'], '|', (d.get('file_published_date') or d.get('created_at') or '')[:10])
