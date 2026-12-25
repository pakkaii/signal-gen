"""masked.py FILE.pdf [regex] [context]: print a PDF's text with EVERY digit replaced by '#', so the layout and
wording of a report can be learned before the frozen choices without seeing a reported figure."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", sys.argv[1], "-"], capture_output=True).stdout.decode("utf-8", "replace")
t = re.sub(r"[0-9０-９]", "#", t)
t = re.sub(r"[△▲＋+\-−–]", "±", t)           # hide signs as well
L = [re.sub(r" {3,}", "   ", x) for x in t.replace("\f", "\n=====PAGE=====\n").split("\n") if x.strip()]
if len(sys.argv) > 2:
    c = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    keep = sorted({j for i, x in enumerate(L) if re.search(sys.argv[2], x) for j in range(max(0, i - c), min(len(L), i + c + 1))})
    p = -2
    for j in keep:
        if j != p + 1: print("  --")
        print(L[j]); p = j
else:
    print("\n".join(L))
