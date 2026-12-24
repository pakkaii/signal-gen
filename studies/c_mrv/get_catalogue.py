"""MRV: the file list of its investor site's file service (MZ; no robots file: 404). Company id read from the addresses of MRV's own files in a web search.
Category names tried: those used by other companies on the same service. Saves data/catalogue_<lang>.json."""
import json, sys
from net import fetch, DATA
CID = '4b56353d-d5d9-435f-bf63-dcbf0a6c25d5'
CATS = ['previa_operacional', 'release_de_resultados', 'central_de_resultados_release_de_resultados', 'central_de_resultados_previa_operacional', 'central_de_resultados', 'previa', 'release',
        'resultados_trimestrais', 'earnings_release', 'press_release', 'comunicados_ao_mercado', 'fatos_relevantes', 'comunicados_e_fatos_relevantes', 'planilhas_interativas', 'planilha_interativa', 'central_de_resultados_release',
        'guidance', 'apresentacoes', 'central_de_resultados_previa', 'central_de_resultados_earnings_release', 'previas_operacionais', 'releases', 'planilha_de_fundamentos']
for lang in ['pt_BR', 'en_US']:
    s, h, b = fetch(f'https://apicatalog.mziq.com/filemanager/company/{CID}/filter/categories/meta', DATA / f'catalogue_{lang}.json',
                    post=json.dumps(dict(categoryInternalNames=CATS, language=lang, published=True)).encode(), refresh='--refresh' in sys.argv)
    print(lang, s, len(b))
    if s != 200: sys.exit(b[:300])
    m = json.loads(b)['data']['document_metas']; print(len(m))
    for d in sorted(m, key=lambda d: d['file_date']):
        print(d['file_date'][:10], d.get('file_year'), d.get('file_quarter'), d['category_internal_name'][-25:], '|', d.get('file_title') or d['file_name_original'], '|', (d.get('file_published_date') or d.get('created_at') or '')[:10])
