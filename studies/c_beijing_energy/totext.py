"""Text of every saved PDF by pypdfium2, to data/txt/. Restartable."""
import pathlib, sys, pypdfium2 as p2
H = pathlib.Path(__file__).resolve().parent; (H / "data/txt").mkdir(exist_ok=True)
for p in sorted((H / "data/docs").glob(sys.argv[1] if len(sys.argv) > 1 else "*.pdf")):
    q = H / "data/txt" / (p.stem + ".txt")
    if q.exists(): continue
    try:
        d = p2.PdfDocument(str(p)); t = "\n\f\n".join(d[i].get_textpage().get_text_range().replace("\r\n", "\n") for i in range(len(d)))
    except Exception as e: print("not readable yet:", p.name, repr(e)[:60]); continue
    q.write_text(t, encoding="utf8"); print(p.stem, len(t), flush=True)
