"""Prints a results document with every figure hidden, to learn its layout before the freeze."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
t = subprocess.run(['pdftotext', '-layout', sys.argv[1], '-'], capture_output=True).stdout.decode('utf-8', 'replace')
t = re.sub(r'\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+|(?<=RMB)\d+|(?<!20)\b\d{3}\b|\b\d{5,}\b', lambda m: '#' * len(m[0]), t)
L = [l for l in t.split('\n') if l.strip()]; a, b = int(sys.argv[2]), int(sys.argv[3]); pat = sys.argv[4] if len(sys.argv) > 4 else None
for i, l in enumerate(L[a:b], a):
    if not pat or re.search(pat, l, re.I): print(i, l[:170])
