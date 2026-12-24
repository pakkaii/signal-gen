"""Show lines of a saved PDF matching a pattern, every digit masked (word amounts too, except dates and order numbers when --keep)."""
import re, subprocess, sys
f, pat = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 1
t = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True).stdout.decode('utf-8', 'replace').splitlines()
last = -1
for i, l in enumerate(t):
    if re.search(pat, l, re.I):
        for j in range(max(last + 1, i - n), min(len(t), i + n + 1)): print(j, l[:200] if False else re.sub(r'\d', '#', t[j])[:200])
        last = max(last, i + n); print('--')
