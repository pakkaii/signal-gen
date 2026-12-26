"""get_notices.py NAME...: saves the company's own dated files to data/pdf and their text beside them."""
import sys
import pypdfium2 as p
from net import fetch, DATA
for n in sys.argv[1:]:
    f = DATA / "pdf" / f"{n}.pdf"
    if not f.exists():
        s, h, b = fetch(f"https://www.yamatokogyo.co.jp/yamato/pdf/{n}.pdf", f)
        if s != 200: print(n, s); continue
    d = p.PdfDocument(f)
    t = "\n\f".join(d[i].get_textpage().get_text_range() for i in range(len(d)))
    (DATA / "pdf" / f"{n}.txt").write_text(t, encoding="utf8"); print(n, len(d), len(t), flush=True)
