"""Text of saved PDFs with pdftotext -layout (local only): data/txt/<kind>_<file>.txt as printed, data/masked/ with every digit except years hidden (for reading before the rules are fixed)."""
import pathlib, re, subprocess
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
def hide(t):
    t = re.sub(r'(?<![\d,.$])20([012]\d)(?![\d,.]\d|\d)', lambda m: 'Y' + ''.join('ABCDEFGHIJ'[int(c)] for c in m[1]), t)
    return re.sub(r'\d', '#', t)
for x in ('txt', 'masked'): (D / x).mkdir(exist_ok=True)
for k in ('mor', 'results'):
    for f in sorted((D / k).glob('*.pdf')):
        o = D / 'txt' / f'{k}_{f.stem}.txt'
        if o.exists(): continue
        t = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(f), '-'], capture_output=True).stdout.decode('utf-8', 'replace')
        o.write_text(t, encoding='utf-8'); (D / 'masked' / o.name).write_text(hide(t), encoding='utf-8')
        print(o.name, len(t))
