"""Text of every saved paper to data/txt (ignored by git); never prints digits."""
import pdfplumber, pathlib
H = pathlib.Path(__file__).resolve().parent / "data"; (H / "txt").mkdir(exist_ok=True)
for f in sorted((H / "pap").glob("*.pdf")):
    o = H / "txt" / (f.stem + ".txt")
    if o.exists(): continue
    with pdfplumber.open(f) as d: o.write_text("\n".join(f"[[p{i}]]\n" + (p.extract_text() or "[no text]") for i, p in enumerate(d.pages, 1)), "utf8")
    print(f.stem, len(o.read_text("utf8")))
