"""Text of every saved PDF -> data/txt/<folder>_<file>.txt (as printed, local only) and data/masked/ (every digit except years hidden, for reading before the rules are fixed)."""
import pathlib, re, logging
from concurrent.futures import ProcessPoolExecutor
import pdfplumber
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
def hide(t): return re.sub(r'\d', '#', re.sub(r'(?<![\d,.])20([012]\d)(?![\d,.]\d|\d)', lambda m: 'Y' + ''.join('ABCDEFGHIJ'[int(c)] for c in m[1]), t))
def one(f):
    logging.disable(logging.WARNING); n = f'{f.parent.name}_{f.stem}.txt'; o = D / 'txt' / n
    if o.exists(): return
    with pdfplumber.open(f) as d: t = '\n'.join(f'#### page {chr(65 + i // 26)}{chr(65 + i % 26)} {i + 1}\n' + (p.extract_text() or '[no text]') for i, p in enumerate(d.pages))
    o.write_text(t, encoding='utf-8'); (D / 'masked' / n).write_text('\n'.join(l if l.startswith('####') else hide(l) for l in t.split('\n')), encoding='utf-8')
if __name__ == '__main__':
    for x in ('txt', 'masked'): (D / x).mkdir(exist_ok=True)
    with ProcessPoolExecutor(6) as ex: list(ex.map(one, sorted(f for k in ('volumes', 'first', 'results', 'reports', 'parent', 'other') for f in (D / k).glob('*.pdf'))))
