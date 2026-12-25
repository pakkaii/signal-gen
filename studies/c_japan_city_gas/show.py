"""show.py DATE KIND [regex] [context]: lines of a saved document with their page number (used after the freeze)."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d, k = sys.argv[1:3]; rx = sys.argv[3]; c = int(sys.argv[4]) if len(sys.argv) > 4 else 0
t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f"data/og/{d}_{k}.pdf", "-"], capture_output=True).stdout.decode("utf-8", "replace")
print("####", d, k)
for i, p in enumerate(t.split("\f"), 1):
    L = [re.sub(" {4,}", "   ", x)[:190] for x in p.split("\n") if x.strip()]
    keep = sorted({j for n, x in enumerate(L) if re.search(rx, x) for j in range(max(0, n - c), min(len(L), n + c + 1))})
    for j in keep: print(f"p{i}|", L[j])
