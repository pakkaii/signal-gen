"""Show a downloaded notice with every digit masked: peek.py FILE [first last page]"""
import sys, re, subprocess, io
f = sys.argv[1]; b = open(f, 'rb').read()
if b[:4] == b'%PDF':
    a = ['-f', sys.argv[2], '-l', sys.argv[3]] if len(sys.argv) > 3 else []
    t = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', *a, f, '-'], capture_output=True).stdout.decode('utf-8', 'replace')
else:
    import openpyxl
    w = openpyxl.load_workbook(io.BytesIO(b), data_only=True); t = ''
    for s in w: t += f'== {s.title}\n' + '\n'.join(' | '.join(str(c)[:45] for c in r if c is not None) for r in s.iter_rows(values_only=True)) + '\n'
t = re.sub(r'\d+', '#', t); t = re.sub(r' {3,}', '   ', t); print('\n'.join(l[:220] for l in t.splitlines() if l.strip()))
