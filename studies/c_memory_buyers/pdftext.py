"""pdftext.py FILE [regex] [width] [--mask]: text of a PDF by page; --mask hides every digit (used before the freeze)."""
import re, sys
import pypdfium2 as p
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
a = [x for x in sys.argv[1:] if not x.startswith("--")]
d = p.PdfDocument(a[0])
for i, q in enumerate(d):
    t = re.sub(r"\s+", " ", q.get_textpage().get_text_range())
    if "--mask" in sys.argv: t = re.sub(r"\d", "#", t)
    if len(a) == 1: print("[p%d]" % (i + 1), t)
    else:
        w = int(a[2]) if len(a) > 2 else 300
        for m in re.finditer(a[1], t, flags=re.I): print("[p%d] ..." % (i + 1), t[max(0, m.start() - w):m.end() + w])
