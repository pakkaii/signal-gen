import re, sys, pdfplumber
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
a, b = int(sys.argv[2]), int(sys.argv[3])
with pdfplumber.open(sys.argv[1]) as d:
    print(len(d.pages))
    for i, p in enumerate(d.pages, 1):
        if a <= i <= b: print(f"--- {i}\n" + (p.extract_text() or ""))
