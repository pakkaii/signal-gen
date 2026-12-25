"""Rows of the segment pages rebuilt from word positions, for releases whose text lines are scattered. words.py FILE PATTERN"""
import re, sys, pdfplumber
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
with pdfplumber.open(sys.argv[1]) as d:
    for i, p in enumerate(d.pages):
        t = p.extract_text() or ""
        if not re.search(sys.argv[2], t):
            continue
        ws = sorted(p.extract_words(), key=lambda w: (w["top"], w["x0"]))
        row, top = [], None
        print("--- page", i + 1)
        for w in ws + [None]:
            if w is None or (top is not None and w["top"] - top > 3.5):
                print(" ".join(x["text"] for x in sorted(row, key=lambda x: x["x0"]))[:200])
                row = []
            if w is None:
                break
            top = w["top"] if not row else top
            row.append(w)
