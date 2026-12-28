"""Lists the drawn blocks, axis numbers and legend words of a completion chart (looks only at the drawing)."""
import sys, re, pdfplumber
def chart(f, pn, x0, y0, x1, y1):
    with pdfplumber.open(f"data/reports/{f}.pdf") as p:
        pg = p.pages[pn - 1]
        box = lambda o: x0 <= o["x0"] and o["x1"] <= x1 + 1 and y0 <= o["top"] and o["bottom"] <= y1
        R = [o for o in pg.rects + pg.curves if box(o)]
        return ([(o["object_type"], round(o["x0"], 1), round(o["x1"], 1), round(o["top"], 2), round(o["bottom"], 2), o.get("fill"), o.get("non_stroking_color"), o.get("stroking_color"), o.get("pts")) for o in R],
                [(round(l["x0"], 1), round(l["x1"], 1), round(l["top"], 2), round(l["bottom"], 2), l.get("stroking_color")) for l in pg.lines if box(l)],
                [(w["text"], round(w["x0"], 1), round(w["x1"], 1), round(w["top"], 2), round(w["bottom"], 2)) for w in pg.extract_words() if box(w)])
if __name__ == "__main__":
    f, pn, *b = sys.argv[1].split(",")
    r, l, w = chart(f, int(pn), *map(float, b))
    n = lambda c: None if c is None else tuple(round(x, 2) for x in c) if isinstance(c, (tuple, list)) else c
    for x in sorted(r, key=lambda x: (x[1], x[3])): print(*x[:6], n(x[6]), n(x[7]), "" if x[0] == "rect" else [(round(a, 1), round(b, 1)) for a, b in x[8][:12]])
    print("LINES"); [print(*x[:4], n(x[4])) for x in l]
    print("WORDS", w)
