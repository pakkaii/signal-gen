"""render.py FILE.pdf PAGE [scale] [x0 y0 x1 y1 as shares]: saves one page as a picture under data/img/ for reading by eye. PAGE 0 = small overview of all pages."""
import pathlib, sys
import pypdfium2 as pdfium
from PIL import Image
f = pathlib.Path(sys.argv[1]); p = int(sys.argv[2]); sc = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
d = pdfium.PdfDocument(str(f)); out = pathlib.Path("data/img"); out.mkdir(parents=True, exist_ok=True)
if p:
    im = d[p - 1].render(scale=sc).to_pil()
    if len(sys.argv) > 7:
        a = [float(x) for x in sys.argv[4:8]]; im = im.crop((int(a[0] * im.width), int(a[1] * im.height), int(a[2] * im.width), int(a[3] * im.height)))
else:
    t = [d[i].render(scale=.45).to_pil() for i in range(min(len(d), 12))]; w = max(x.width for x in t); h = max(x.height for x in t)
    im = Image.new("RGB", (w * 4, h * ((len(t) + 3) // 4)), "white")
    for i, x in enumerate(t): im.paste(x, (i % 4 * w, i // 4 * h))
im = im.convert("RGB"); n = out / f"{f.stem}_{p}.png"; im.save(n); print(n, im.size, len(d))
