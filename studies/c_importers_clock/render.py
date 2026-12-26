"""Renders PDF pages to PNG (local): render.py kid/ar2014 [scale] [pages like 3,4]"""
import sys, pathlib, pypdfium2 as p
D = pathlib.Path(__file__).resolve().parent / 'data'
d = p.PdfDocument(D / (sys.argv[1] + '.pdf')); sc = float(sys.argv[2]) if len(sys.argv) > 2 else 3
pg = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(1, len(d) + 1)
o = D / 'png'; o.mkdir(exist_ok=True)
for i in pg:
    d[i - 1].render(scale=sc).to_pil().save(o / f'{pathlib.Path(sys.argv[1]).stem}_p{i:02d}.png')
print(len(d))
