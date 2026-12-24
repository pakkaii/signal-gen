"""Prints parts of a results document with every digit of the figures masked (years kept), so definitions can be read before the rules are fixed."""
import re, sys, pathlib
import pypdfium2
sys.stdout.reconfigure(encoding='utf-8')
f, pat, w = sys.argv[1], sys.argv[2], int(sys.argv[3])
t = '\n'.join(p.get_textpage().get_text_range() for p in pypdfium2.PdfDocument(f)); t = re.sub(r'\b(?!20[012]\d\b)[\d,.]*\d', lambda m: re.sub(r'\d', '#', m[0]), t)
t = re.sub(r'\b(in|de)creased?\b|\bdecline\w*|\bdropp?\w*|\brose\b|\bgr[eo]wt?h?\b|\bfell\b|\bhigher\b|\blower\b', '[MOVE]', t, flags=re.I); t = re.sub(r'\s+', ' ', t)
last = -1
for m in re.finditer(pat, t, re.I):
    if m.start() < last: continue
    print('>>', t[max(0, m.start() - w):m.end() + w]); last = m.end() + w
