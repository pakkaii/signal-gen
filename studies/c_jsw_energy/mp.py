"""mp.py FILE REGEX : prints whole pages whose text matches, layout kept, every digit shown as # (dates too)."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
t = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', sys.argv[1], '-'], capture_output=True).stdout.decode('utf8', 'replace')
for n, p in enumerate(t.split('\f'), 1):
    if re.search(sys.argv[2], p, re.S):
        print(f'=== page {n}'); print('\n'.join(re.sub(r'\d', '#', l)[:230] for l in p.splitlines() if l.strip()))
