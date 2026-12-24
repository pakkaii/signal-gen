"""Any mention of the motoring school (or of revenue) in the company's notices between results."""
import pathlib, re, sys, pypdfium2
sys.stdout.reconfigure(encoding='utf-8')
for f in sorted(pathlib.Path('data/alerts').glob('*.pdf')) + sorted(pathlib.Path('data/other').glob('*.pdf')):
    d = pypdfium2.PdfDocument(f); t = re.sub(r'\s+', ' ', ' '.join(p.get_textpage().get_text_range() for p in d)); hits = list(re.finditer(r'motoring|driving|revenue|turnover|course fee|Alpha Hero', t, re.I))
    print('##', f.name, len(d), 'pages', len(t), 'chars', len(hits), 'hits')
    m = re.search(r'(expect|estimat|anticipat)\w* .{0,900}', t)
    if 'alerts' in str(f) and m: print('   ', m[0][:700])
    else:
        for h in hits[:6]: print('   -', t[max(0, h.start() - 80):h.end() + 160])
