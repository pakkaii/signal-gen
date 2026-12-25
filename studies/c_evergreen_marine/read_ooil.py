import pdfplumber,glob,logging
logging.disable(30)
for f in sorted(glob.glob('data/ooil/ar*.pdf')):
    with pdfplumber.open(f) as d:
        for i,p in enumerate(d.pages):
            t=p.extract_text() or ''
            if 'unker c' in t or 'unker C' in t:
                for l in t.split('\n'):
                    if any(k in l for k in ('unker c','unker C','otal operating c','perating costs','argo costs','argo Costs')): print(f[-10:],i+1,l[:170],flush=True)
