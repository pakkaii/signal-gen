"""sheet.py OUT.png COLS SCALE x0 y0 x1 y1 FILE.pdf:PAGE ...: puts the same cut of several pages side by side, for reading by eye (data/img/, local)."""
import sys
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
o, cols, sc = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); a = [float(x) for x in sys.argv[4:8]]; t = []
for s in sys.argv[8:]:
    f, p = s.rsplit(":", 1); im = pdfium.PdfDocument(f)[int(p) - 1].render(scale=sc).to_pil().convert("RGB")
    im = im.crop((int(a[0] * im.width), int(a[1] * im.height), int(a[2] * im.width), int(a[3] * im.height)))
    ImageDraw.Draw(im).text((4, 2), f.split("/")[-1], fill="red"); t.append(im)
w, h = max(x.width for x in t), max(x.height for x in t); S = Image.new("RGB", (w * cols, h * ((len(t) + cols - 1) // cols)), "white")
for i, x in enumerate(t): S.paste(x, (i % cols * w, i // cols * h))
import os; os.makedirs("data/img", exist_ok=True); S.save("data/img/" + o); print(S.size)
