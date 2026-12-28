"""Layout check: prints lines of a saved report with every digit replaced by #. masked.py KEY REGEX [context]; add --open to show digits."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
k, rx = sys.argv[1:3]; c = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 0
t = subprocess.run(['pdftotext', '-layout', f'data/reports/{k}.pdf', '-'], capture_output=True).stdout.decode('utf8', 'replace').replace('\r', '').split('\n')
show = set()
for i, l in enumerate(t):
    if re.search(rx, l, re.I): show |= set(range(max(0, i - c), min(len(t), i + c + 1)))
last = -1
for i in sorted(show):
    if i != last + 1: print('--')
    last = i
    l = t[i][:210]
    print(i, l if '--open' in sys.argv else re.sub(r'\d', '#', l))
