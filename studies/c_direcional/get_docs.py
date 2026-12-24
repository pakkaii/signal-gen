"""Direcional: downloads each quarter's operating preview (previa) and results release, Portuguese, 2013Q1 to 2026Q3, to data/pdf/. 10 s apart."""
import json, sys
from net import fetch, DATA
m = json.loads((DATA / 'catalogue_pt_BR.json').read_text(encoding='utf-8'))['data']['document_metas']
K = {'central_de_resultados_previa_operacional': 'previa', 'central_de_resultados_release_de_resultados': 'release'}
rows = sorted(((d['file_year'], d['file_quarter'], K[d['category_internal_name']], d['file_url'] or d['link_url']) for d in m if d['category_internal_name'] in K and d['file_year'] >= 2013))
seen = set()
for y, q, k, u in rows:
    n = f'{y}Q{q}_{k}'
    if n in seen: print('SECOND FILE', n, u); n += '_b'
    seen.add(n)
    s, h, b = fetch(u, DATA / 'pdf' / (n + '.pdf'))
    print(n, s, len(b), b[:5], u, flush=True)
    if s in (401, 403, 429): sys.exit('refused, stopping')
