"""Print a notice of the arm with every line that names a profit, loss or comprehensive income hidden.
Used for the share check before the rules are fixed: revenue, assets and equity may be seen, profit not."""
import re, sys, pdfplumber
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
bad = re.compile(r"profit|loss|income|earning|利润|利潤|溢利|亏损|虧損|收益|EBIT", re.I)
for i, p in enumerate(pdfplumber.open(sys.argv[1]).pages, 1):
    print(f"--- page {i}")
    for l in (p.extract_text() or "").splitlines():
        print(re.sub(r"\d", "#", l) + "   <hidden>" if bad.search(l) else l)
