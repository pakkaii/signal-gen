"""data/peers.csv: owners' profit of five large insurers, January to March and January to September, with the year-ago figure and the growth printed
beside it. First reading: rule below on pdfplumber's text. Check: the printed growth must match the two figures. What the rule cannot read is listed."""
import csv, logging, pathlib, re; logging.disable(logging.CRITICAL)
import pdfplumber, pypdfium2
H = pathlib.Path(__file__).resolve().parent
NAME = {"02628": "China Life", "02601": "China Pacific", "01336": "New China Life", "02318": "Ping An", "01339": "PICC"}
B = r"\(?-?\d{1,3}(?:,\d{3})+\)?|\(?-?\d{3}\)?"; G = r"\(?[-–+]?\s?[\d,]+\.\d\)?"
val = lambda s: (-1 if re.match(r"[(\-–]", s) else 1) * float(re.sub(r"[^\d.]", "", s))
# read by eye where the rule finds nothing or takes the third quarter alone: (file, profit, printed growth in %)
EYE = {"01336_20211028": (11954, 7.6), "01336_20231027": (9542, -15.5), "01336_20240429": (4942, -28.6), "01336_20251030": (32857, 58.9), "02601_20211029": (22686, 15.5), "02601_20220428": (5437, -36.4), "02601_20221028": (20272, -10.6),
       "02601_20230427": (11626, 27.4), "02601_20231027": (23149, -24.4), "02601_20240426": (11759, 1.1), "02601_20241030": (38310, 65.5), "02601_20251031": (45700, 19.3), "02628_20211028": (48502, 3.0), "02628_20220427": (15178, -46.9),
       "02628_20230427": (17885, 18.0), "02628_20241030": (104523, 173.9), "02628_20251030": (167804, 60.5)}
rows, notes = [], []
for p in sorted((H / "data" / "peers").glob("*.pdf")):
    code, d = p.stem.split("_"); y, q1 = int(d[:4]), d[4:6] == "04"; found = []
    for reader in (1, 2):
        if reader == 1:
            with pdfplumber.open(p) as f: t = "\n".join((x.extract_text() or "") for x in f.pages[:16])
        else: t = "\n".join(x.get_textpage().get_text_range() for x in list(pypdfium2.PdfDocument(p))[:16])
        t = re.sub(r"[ \t\r]+", " ", t); best = None
        for m in re.finditer(r"net ?profits? ?(?:note\s*(?:\d )?|\(note\)|attributable)", t, re.I):
            s = t[m.start():m.start() + 330]
            for g in re.finditer(rf"({B})\s+({B})\s+(?:\+)?({G})\s?%?", s):
                a, b, c = val(g[1]), val(g[2]), val(g[3])
                if b and abs(b) > 500 and abs((a / b - 1) * 100 - c) < .15: best = (a, b, c); break
            if best: break
        found.append(best)
    if p.stem in EYE:
        a, c = EYE[p.stem]; two = ["\n".join((x.extract_text() or "") for x in pdfplumber.open(p).pages[:8]), "\n".join(x.get_textpage().get_text_range() for x in list(pypdfium2.PdfDocument(p))[:8])]
        if not all((f"{a:,}" in t or f"{a / 1000:.3f}" in t) and f"{abs(c):.1f}" in t for t in two): notes.append((p.stem, "typed figure not found twice"))
        found = [(float(a), a / (1 + c / 100), c)] * 2
    if found[0] is None and found[1] is None: notes.append((p.stem, "not read")); continue
    if found[0] != found[1]: notes.append((p.stem, "readings differ", found))
    a, b, c = found[0] or found[1]; rows.append((NAME[code], "3" if q1 else "9", y, a, b, f"{d[:4]}-{d[4:6]}-{d[6:]}")); print(NAME[code], "3" if q1 else "9", y, a, b, c)
with open(H / "data" / "peers.csv", "w", newline="", encoding="utf8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["peer", "span", "year", "profit", "year_ago", "printed"]); w.writerows(rows)
print(len(rows), "read; to look at:"); [print("  ", n) for n in notes]
