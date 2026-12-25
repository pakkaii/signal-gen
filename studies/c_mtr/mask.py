"""mask.py FILE.pdf [first] [last] [regex]: prints a document's words with EVERY digit replaced by 9, so that labels and
table layout can be read before the freeze without seeing any figure."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
a = sys.argv
t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", a[1], "-"], capture_output=True).stdout.decode("utf-8", "replace")
pages = t.split("\f")
lo, hi = int(a[2]) if len(a) > 2 else 1, int(a[3]) if len(a) > 3 else len(pages)
for i in range(lo, min(hi, len(pages)) + 1):
    if len(a) > 4 and not re.search(a[4], pages[i - 1]): continue
    print(f"--- page {i}")
    for l in pages[i - 1].splitlines():
        if l.strip(): print(re.sub(r"\s{3,}", "   ", re.sub(r"[+\-△▲(]?\d[\d,.]*\)?", "9", l))[:170])
