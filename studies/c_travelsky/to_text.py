"""Saves the text of each downloaded paper to data/text (page breaks marked).  mask FILES REGEX prints matching lines with every digit hidden: used for layouts before the rules were fixed."""
import pathlib, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace'); D = pathlib.Path(__file__).resolve().parent / 'data'; T = D / 'text'; T.mkdir(exist_ok=True)
if len(sys.argv) > 1 and sys.argv[1] == 'mask':
    for f in sorted(T.glob(sys.argv[2])):
        print('==', f.name); p = 1
        for l in f.read_text(encoding='utf-8').split('\n'):
            if l.startswith('=== page'): p = l[9:]; continue
            if re.search(sys.argv[3], l, re.I): print(p, re.sub(r'\d', '#', re.sub(r'\b20([012])(\d)\b(?![,.]\d)', lambda m: 'Y' + 'abc'[int(m[1])] + 'abcdefghij'[int(m[2])], l))[:230])
else:
    import pdfplumber
    for f in sorted(list(D.glob('results/*.pdf')) + list(D.glob('notices/*.pdf')) + list(D.glob('other/*.pdf'))):
        o = T / (f.parent.name + '_' + f.stem + '.txt')
        if o.exists(): continue
        with pdfplumber.open(f) as d: o.write_text('\n'.join(f'=== page {i}\n' + (p.extract_text() or '[no text]') for i, p in enumerate(d.pages, 1)), encoding='utf-8')
        print(o.name, flush=True)
