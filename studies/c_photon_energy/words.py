"""words.py: reads the Czech block of a monthly report by word position (rows on the page are drawn at slightly
different heights, so plain text jumbles them). Returns rows of (text, x0, x1, y)."""
import re, sys, pdfplumber
def czech_page(path):
    with pdfplumber.open(path) as pdf:
        for i, p in enumerate(pdf.pages):
            t = p.extract_text() or ""
            if "Komorovice" in t and re.search(r"Total\s+Czech|Czech PP|Zv[ií]kov", t):
                W = p.extract_words(x_tolerance=1.5, y_tolerance=2, keep_blank_chars=False)
                return i + 1, p.width, W
    return None, None, []
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    n, w, W = czech_page(sys.argv[1])
    y0 = min(x["top"] for x in W if x["text"].startswith("Komorovice")) - 40
    y1 = max(x["top"] for x in W if x["text"].startswith("Babin")) if any(x["text"].startswith("Babin") for x in W) else y0 + 250
    lim = float(sys.argv[2]) if len(sys.argv) > 2 else 0      # digits left of this x are shown, the rest masked
    print("page", n, "width", w)
    rows = {}
    for x in W:
        if y0 <= x["top"] <= y1 + 12: rows.setdefault(round(x["top"]), []).append(x)
    for y in sorted(rows):
        print(y, " ".join(f"{x['text'] if x['x1'] < lim else re.sub(chr(92)+'d', '#', x['text'])}@{x['x0']:.0f}" for x in sorted(rows[y], key=lambda x: x["x0"])))
