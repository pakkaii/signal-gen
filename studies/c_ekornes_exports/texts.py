"""Turns the saved papers into text (data/texts/). look.py shows them with every digit hidden."""
import pathlib, pypdfium2 as p
H = pathlib.Path(__file__).resolve().parent / "data"; (H / "texts").mkdir(exist_ok=True)
for f in sorted((H / "papers").glob("*.pdf")):
    o = H / "texts" / (f.stem + ".txt")
    if o.exists(): continue
    try: d = p.PdfDocument(str(f))
    except Exception as e: print("not readable yet", f.name, e); continue   # noqa: BLE001
    o.write_text("\n".join(f"=== page {i + 1}\n" + d[i].get_textpage().get_text_range() for i in range(len(d))), encoding="utf-8"); print(o.name, len(d), o.stat().st_size)
