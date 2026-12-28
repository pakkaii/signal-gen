"""Opens notices from the French open archive one by one and keeps those of Voltalia (others are deleted at once). Prints the production lines with every digit masked. Usage: dila_get.py EQS/2020/01/FCEQS000984_20200122.pdf ..."""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net, pdfplumber
for x in sys.argv[1:]:
    p = net.DATA/'releases'/x.split('/')[-1]
    s, h, b = net.fetch('https://echanges.dila.gouv.fr/OPENDATA/AMF/'+x, p)
    if s != 200: sys.exit(f'stopped: {s}')
    try:
        with pdfplumber.open(p) as f: t = "\n".join((q.extract_text() or "") for q in f.pages); n = len(f.pages)
    except Exception as e: t = ''; print('unreadable', str(e)[:80])
    if 'oltalia' in t[:4000]:
        print(x, 'VOLTALIA, pages', n); m = re.sub(r'\d', '#', t); L = m.split('\n')
        print('\n'.join(L[:4]))
        for i, l in enumerate(L):
            if re.match(r'(Brazil|Br[ée]sil)\b', l): print('   ', L[i-3][:90], '|', L[i-1][:90], '|', l[:120])
    else: print(x, 'other company, deleted'); p.unlink()
