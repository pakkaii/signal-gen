"""Print a document with every digit (and minus sign or bracket before it) hidden: masked.py FILE [grep-pattern]"""
import re, sys, pdfplumber
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pat = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 else None
for i, p in enumerate(pdfplumber.open(sys.argv[1]).pages, 1):
    for l in (p.extract_text() or "").splitlines():
        if pat is None or pat.search(l): print(i, re.sub(r"[-–(]?\d", "#", l))
