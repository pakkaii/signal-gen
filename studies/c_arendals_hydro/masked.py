"""Shows a file's text with every digit hidden (years kept), for layouts and wording before the rules are fixed.  masked.py FILE [regex] [lines of context]"""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
f, rx, c = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, int(sys.argv[3]) if len(sys.argv) > 3 else 0
t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf-8", "replace") if f.endswith(".pdf") else open(f, encoding="utf-8").read()
hide = lambda l: re.sub(r"(?<![\d.,])(?!(?:19|20)\d\d(?![\d,.]\d|\d))\d[\d.,]*|\d{5,}", lambda m: re.sub(r"\d", "#", m.group(0)), l)
L = t.replace("\f", "\n<<page>>\n").split("\n"); keep = set()
for i, l in enumerate(L):
    if l.strip() and (not rx or re.search(rx, l, re.I)): keep |= set(range(i - c, i + c + 1))
for i in sorted(keep):
    if 0 <= i < len(L) and L[i].strip(): print(i, hide(L[i])[:230])
