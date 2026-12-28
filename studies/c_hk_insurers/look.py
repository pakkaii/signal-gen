import logging, re, sys, pdfplumber; logging.disable(logging.CRITICAL)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
for f in sys.argv[2:]:
    print("==", f[-32:]); n = 0
    with pdfplumber.open(f) as d:
        for i, p in enumerate(d.pages, 1):
            for l in (p.extract_text() or "").splitlines():
                if re.search(sys.argv[1], l, re.I) and re.search(r"\d{2,},\d|\d\.\d{2}", l): print("  ", i, l[:150]); n += 1
            p.close()
            if n > 7: break
