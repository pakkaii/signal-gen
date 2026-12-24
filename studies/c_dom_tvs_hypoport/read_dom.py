"""Prints the handover paragraph of every early notice, for reading. Dates come from the events page."""
import re, html, subprocess, pathlib, urllib.parse as up
D = pathlib.Path('data/dom_notice')
def pdf(p):
    t = p.with_suffix('.txt')
    if not t.exists(): subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(p), str(t)])
    return t.read_text(encoding='utf-8', errors='replace')
if __name__ == '__main__':
    for p in sorted(D.glob('*.pdf')):
        t = pdf(p); i = [m.start() for m in re.finditer(r'(?i)przekazania\s*\n', t)]; d = re.search(r'Warszawa,?\s*(\d.{4,30}r)', t)
        print('##', p.name[:80], '|', d and d[1]); print(re.sub(r'\s+', ' ', t[i[0]:i[0] + 1000]) if i else 'NONE ' + str(len(t)))
