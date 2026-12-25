"""show.py FILE.pdf REGEX [lines after] [lines before]: prints the lines of a saved PDF around each match, with page numbers."""
import logging, re, sys, pdfplumber
sys.stdout.reconfigure(encoding="utf-8"); logging.disable(50); a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else 0
with pdfplumber.open(sys.argv[1]) as d:
    for i, p in enumerate(d.pages, 1):
        L = (p.extract_text() or "").split("\n")
        for j, l in enumerate(L):
            if re.search(sys.argv[2], l): print(f"p{i}:", "\n     ".join(L[max(0, j - b):j + a + 1]))
