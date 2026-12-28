"""Finds the owners' profit lines of every results announcement (first pass: pdfplumber lines; second pass: pypdfium2 text). Prints candidates."""
import pathlib, re, sys
import logging; logging.disable(logging.CRITICAL)
import pdfplumber, pypdfium2
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = pathlib.Path(__file__).resolve().parent
P = {"tai": r"^\s*(Profit|\(?Loss\)?|Profit/\(loss\)) attributable to owners", "re": r"^\s*[-–—]?\s*Equity (shareholders|holders) of the parent|Net profit attributable to equity", "za": r"^\s*[-–—]?\s*(Owners of the parent|Equity (owners|holders) of the (Company|parent)|Net (profit|loss|\(loss\)|profit/\(loss\)).*attributable to)"}
for p in sorted((H / "data" / "results").glob((sys.argv[1] if len(sys.argv) > 1 else "") + "*.pdf")):
    c = p.name.split("_")[0]; print("==", p.name[:12])
    for i, q in enumerate(pypdfium2.PdfDocument(p)):
        for l in q.get_textpage().get_text_range().splitlines():
            if re.search(P[c], l, re.I) and re.search(r"\d,\d{3}|\d\.\d\d|\d{2},", l): print("  ", i + 1, l.strip()[:150])
