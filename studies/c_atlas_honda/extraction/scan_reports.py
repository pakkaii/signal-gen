"""Turn each report into text and list the lines that carry sales, period headings and approval dates."""
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
SALE = re.compile(r"^\W*(sales *[-–] *net|sales(?= {2,})|gross sales|net sales|net revenue|revenue|turnover)\b.*\d{1,3},\d{3}", re.I)
AUTH = re.compile(r"authori[sz]ed\s+for|date of authori[sz]ation|^\s*dated?\s*:|^\s*karachi\s*:", re.I)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

for pdf in sorted((HERE / "data").glob("*.pdf")):
    txt = pdf.with_suffix(".txt")
    if not txt.exists():
        subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), str(txt)], timeout=100)
    pages = txt.read_text(encoding="utf-8", errors="replace").split("\f")
    print(f"\n=== {pdf.name} pages {len(pages)-1} chars {sum(map(len, pages))}")
    for i, p in enumerate(pages, 1):
        ls = p.splitlines()
        for j, l in enumerate(ls):
            if SALE.search(l):
                print(f" p{i} SALE {re.sub(r' {2,}', '  ', l)[:170]}")
            elif AUTH.search(l):
                print(f" p{i} DATE {re.sub(r' {2,}', '  ', l)[:150]} | {re.sub(r' {2,}', '  ', ls[j+1])[:70] if j+1 < len(ls) else ''}")
