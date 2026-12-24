import json,io
from net import fetch, DATA
import pdfplumber
m=json.loads((DATA/'catalogue_en_US.json').read_text(encoding='utf-8'))['data']['document_metas']
for y,q in ((2016,1),(2018,2)):
    d=[x for x in m if x['file_year']==y and x['file_quarter']==q and x['category_internal_name']=='central_de_resultados_release'][0]
    s,h,b=fetch(d['file_url'],DATA/'pdf_en'/f'{y}Q{q}_release.pdf'); print(s,len(b))
    t='\n'.join((p.extract_text() or '') for p in pdfplumber.open(io.BytesIO(b)).pages)
    import re
    print([re.sub(r'\d','#',l)[:150] for l in t.split('\n') if re.search('net (operating )?revenue|unearned|to be recognized|Cancell|net sales',l,re.I)][:25])
