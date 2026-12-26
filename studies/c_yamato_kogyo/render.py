"""render.py NAME [scale]: finds the income-statement page of a saved PDF and draws it to data/png (local); prints page numbers."""
import pathlib, sys, pypdfium2 as p
D = pathlib.Path(__file__).resolve().parent / "data"; (D / "png").mkdir(exist_ok=True)
for n in sys.argv[1:]:
    d = p.PdfDocument(D / "pdf" / f"{n}.pdf"); out = []
    for i in range(len(d)):
        t = d[i].get_textpage().get_text_range()
        if "による投資" in t and "売上原価" in t and "荷造運搬費" in t:
            im = d[i].render(scale=1.5).to_pil(); im.save(D / "png" / f"{n}_pl.png"); out.append((i + 1, im.size))
    print(n, "pages", len(d), "income statement", out)
