"""Renders pages of a scanned PDF to PNG in data/img/. Usage: pages.py key [first last] [scale]"""
import sys, pathlib, pypdfium2 as p
D = pathlib.Path(__file__).resolve().parent / "data"; (D / "img").mkdir(exist_ok=True)
k = sys.argv[1]; doc = p.PdfDocument(D / f"{k}.pdf"); n = len(doc)
a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, n)
s = float(sys.argv[4]) if len(sys.argv) > 4 else 2
for i in range(a, min(b, n) + 1):
    doc[i - 1].render(scale=s).to_pil().convert("L").save(D / "img" / f"{k}_{i:03d}.png")
print(k, n, "pages")
