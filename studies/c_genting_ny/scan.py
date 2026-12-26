"""Turns pages of the four picture-only reports into images to be read by eye:  scan.py QUARTER first last"""
import sys, pathlib, pypdfium2 as p
H = pathlib.Path(__file__).resolve().parent / "data"; q, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
d = p.PdfDocument(H / "reports" / f"r{q}.pdf"); (H / "scan").mkdir(exist_ok=True); print(q, len(d), "pages")
from PIL import Image
im = [d[i].render(scale=float(sys.argv[4]) if len(sys.argv) > 4 else .55).to_pil().convert("L") for i in range(a, min(b, len(d)))]
W = Image.new("L", (sum(i.width for i in im), max(i.height for i in im)), 255); x = 0
for i in im: W.paste(i, (x, 0)); x += i.width
W.save(H / "scan" / f"{q}_{a}.png"); print(W.size)
