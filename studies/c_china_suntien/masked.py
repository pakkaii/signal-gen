"""Prints a notice with every digit hidden, to learn its layout before the rules are fixed. masked.py FILE [first last]"""
import re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
t = subprocess.run(['pdftotext', '-layout', sys.argv[1], '-'], capture_output=True).stdout.decode('utf-8', 'replace')
L = [re.sub(r'\d', '#', l)[:175] for l in t.split('\n') if l.strip()]
a, b = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 200)
print('\n'.join(L[a:b]))
