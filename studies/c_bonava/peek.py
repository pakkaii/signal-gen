"""Shows report pages with every digit masked (used before the rules were fixed)."""
import re, subprocess, sys
f, pat, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
t = subprocess.run(["pdftotext", "-layout", f"data/reports/{f}.pdf", "-"], capture_output=True).stdout.decode("utf-8", "replace")
L = re.sub(r"\d", "9", t).split("\n")
last = -1
for i, x in enumerate(L):
    if re.search(pat, x, re.I):
        for j in range(max(last + 1, i - b), min(len(L), i + a + 1)):
            print(j, L[j][:210])
        last = max(last, i + a)
        print("..")
