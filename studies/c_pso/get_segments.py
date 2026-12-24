"""Print the operating-segment note (petroleum products net sales) and dates from every PSO report whose text can be read."""
import pypdfium2 as p, re, glob, sys, os
sys.stdout.reconfigure(encoding='utf8')
for f in sorted(glob.glob('data/rep/*.pdf')):
    if os.path.getsize(f) > 2.2e8 and '--big' not in sys.argv: print('##', os.path.basename(f), 'big, skipped'); continue
    try: d = p.PdfDocument(f)
    except Exception as e: print('##', f, e); continue
    n = 0; print('##', os.path.basename(f), len(d))
    for i in range(len(d)):
        t = d[i].get_textpage().get_text_range(); n += len(t)
        if re.search(r'Petroleum\s+Products', t, re.I) and re.search(r'segment', t, re.I) and re.search(r'LNG|Liquefied|Natural\s+Gas', t, re.I) and re.search(r'\d{2,3},\d{3},\d{3}', t):
            s = re.sub(r'\s+', ' ', t); j = [m.start() for m in re.finditer(r'(Petroleum Products|Segment (wise|results|revenue)|operating segments)', s, re.I)]
            print(' p', i + 1, s[max(0, j[0] - 300):j[0] + 1300] if j else s[:900])
    print('   chars', n)
