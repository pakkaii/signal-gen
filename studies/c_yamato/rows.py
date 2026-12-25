"""rows.py FILE REGEX [tolerance]: prints matching pages as table rows, grouping words by height on the page."""
import re, sys, pdfplumber, logging
logging.disable(50); sys.stdout.reconfigure(encoding="utf-8", errors="replace")
def rows(path, rx, tol=5.0):
    out = []
    with pdfplumber.open(path) as d:
        for i, pg in enumerate(d.pages, 1):
            t = pg.extract_text() or ""
            if not re.search(rx, re.sub(r"\s", "", t)): continue
            w = sorted(pg.extract_words(x_tolerance=2), key=lambda x: (x["top"] + x["bottom"]) / 2)
            L, cur, y = [], [], None
            for x in w:
                m = (x["top"] + x["bottom"]) / 2
                if y is None or m - y <= tol: cur.append(x)
                else: L.append(cur); cur = [x]
                y = m
            L.append(cur)
            out.append((i, [" ".join(z["text"] for z in sorted(l, key=lambda z: z["x0"])) for l in L]))
    return out
if __name__ == "__main__":
    for i, L in rows(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 5):
        print("-- page", i); [print("  ", l[:200]) for l in L]
