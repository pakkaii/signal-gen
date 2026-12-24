"""Pictures of pages for reading by eye (most MRV tables are pictures). shot.py KIND DPI QUARTER:PAGE[,PAGE][@top-bottom in %] ... -> data/shots/<name>.png, stacked; shot.py find KIND pattern lists pages whose text matches."""
import pathlib, re, sys
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
H = pathlib.Path(__file__).resolve().parent; O = H / 'data/shots'; O.mkdir(exist_ok=True)
if sys.argv[1] == 'find':
    for f in sorted((H / 'data/txt').glob(f'*_{sys.argv[2]}.txt')):
        parts = re.split(r'##### page (\d+)', f.read_text(encoding='utf-8'))
        print(f.stem[:6], [int(parts[i]) for i in range(1, len(parts), 2) if re.search(sys.argv[3], parts[i + 1], re.I)], 'of', len(parts) // 2)
    sys.exit()
kind, dpi, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]; ims = []
for a in sys.argv[4:]:
    a, _, crop = a.partition('@'); q, _, pp = a.partition(':'); t, b = (int(x) / 100 for x in crop.split('-')) if crop else (0, 1)
    d = pdfium.PdfDocument(H / f'data/pdf/{q}_{kind}.pdf')
    for p in pp.split(','):
        im = d[int(p) - 1].render(scale=dpi / 72).to_pil().convert('RGB'); im = im.crop((0, int(im.height * t), im.width, int(im.height * b)))
        ImageDraw.Draw(im).text((4, 2), f'{q} p{p}', fill='red', font_size=22); ims.append(im)
C = min(int(__import__("os").environ.get("COLS", 2)), len(ims)); rows = [ims[i:i + C] for i in range(0, len(ims), C)]; w = max(i.width for i in ims)
out = Image.new('RGB', (w * C, sum(max(i.height for i in r) for r in rows)), 'white'); y = 0
for r in rows:
    for k, i in enumerate(r): out.paste(i, (w * k, y))
    y += max(i.height for i in r)
out.save(O / f'{name}.png'); print(out.size)
