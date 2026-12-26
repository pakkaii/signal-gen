"""Text of a saved notice, digits masked unless --plain."""
import pdfplumber, re, sys, logging
logging.disable(50); sys.stdout.reconfigure(encoding="utf-8")
with pdfplumber.open(sys.argv[1]) as p:
    t = "\n=== page\n".join(x.extract_text() or "" for x in p.pages)
print(t if "--plain" in sys.argv else re.sub(r"\d", "#", t))
