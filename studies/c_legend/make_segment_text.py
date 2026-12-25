"""Segment tables printed sideways: turns the characters of those pages upright and writes the lines to data/txt/side_<file>.txt (local only)."""
import logging, pathlib, sys
import pdfplumber
logging.disable(logging.WARNING); D = pathlib.Path(__file__).resolve().parent / 'data'
for f in sorted((D / 'results').glob('*.pdf')):
    o = D / 'txt' / f'side_{f.stem}.txt'
    if o.exists() or '20150616' in f.name: continue
    out = []
    with pdfplumber.open(f) as d:
        for n, p in enumerate(d.pages, 1):
            C = [c for c in p.chars if not c['upright']]
            if len(C) < 300: continue
            up = C[0]['matrix'][1] > 0                                     # True: the text runs from the bottom of the page to the top
            rows = {}
            for c in C:
                x = (c['x0'] + c['x1']) / 2; k = next((r for r in rows if abs(r - x) < 2.5), None); rows.setdefault(x if k is None else k, []).append(c)
            out.append(f'#### page {n}')
            for r in sorted(rows, reverse=not up):
                L = sorted(rows[r], key=lambda c: c['bottom'], reverse=True) if up else sorted(rows[r], key=lambda c: c['top']); s = ''; last = None
                for c in L:
                    a, b = (-c['bottom'], -c['top']) if up else (c['top'], c['bottom'])
                    if last is not None and a - last > 1.5: s += ' '
                    s += c['text']; last = b
                out.append(' '.join(s.split()))
    o.write_text('\n'.join(out), encoding='utf-8'); print(f.name, sum(l.startswith('####') for l in out))
