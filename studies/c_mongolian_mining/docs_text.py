"""Turns the saved documents into text (data/docs/*.txt)."""
import glob, os, pdfplumber
for f in sorted(glob.glob("data/docs/*.pdf")):
    o = f[:-4] + ".txt"
    if not os.path.exists(o):
        with pdfplumber.open(f) as d:
            t = "\n".join(f"[page {i}]\n" + (p.extract_text() or "") for i, p in enumerate(d.pages, 1))
        open(o, "w", encoding="utf-8").write(t)
