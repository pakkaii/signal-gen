"""Prints the pages of the annual reports that list principal subsidiaries, digits hidden except share percentages (which hold no revenue)."""
import re, sys, pathlib, pdfplumber, logging
logging.disable(30); sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent
for a in sys.argv[1:]:
    f = next((H / 'data/reports').glob(a + '*.pdf')); o = H / 'data/masked' / f'subs_{f.stem}.txt'
    with pdfplumber.open(f) as d:
        out = []
        for i, p in enumerate(d.pages):
            if i < len(d.pages) * .5: continue
            t = p.extract_text() or ''
            if re.search(r'principal\s*subsidiaries', t, re.I) and re.search(r'terminal|port|harbour', t, re.I): out.append(f'#### {i + 1}\n' + re.sub(r'\d{3,}|\d+,\d+', '#', t))
    o.write_text('\n'.join(out), encoding='utf-8'); print(o.name, len(out))
