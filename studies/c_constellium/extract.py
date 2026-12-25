"""Prints the rows needed from each saved release: words on the same height as the label (pdfplumber)."""
import re, sys, pathlib, pdfplumber
sys.stdout.reconfigure(encoding="utf-8")
LAB = re.compile(r"^(Metal price lag|Shipments \(|Total shipments|Total Shipments|Cost of sales|Inventories)", re.I)
qs = sys.argv[1:] or sorted(p.stem for p in pathlib.Path("data/pdf").glob("20??Q?.pdf"))
for q in qs:
    print("==", q)
    with pdfplumber.open(f"data/pdf/{q}.pdf") as pdf:
        for i, pg in enumerate(pdf.pages, 1):
            W = pg.extract_words(keep_blank_chars=False, x_tolerance=1.5)
            rows = []
            for w in sorted(W, key=lambda w: (w["top"] + w["bottom"]) / 2):
                y = (w["top"] + w["bottom"]) / 2
                if rows and abs(rows[-1][0] - y) < 3:
                    rows[-1][1].append(w)
                else:
                    rows.append([y, [w]])
            for y, r in rows:
                t = " ".join(w["text"] for w in sorted(r, key=lambda w: w["x0"]))
                if LAB.search(t) and re.search(r"\d", t) and len(t) < 160:
                    print(f"  p{i}: {t}")
