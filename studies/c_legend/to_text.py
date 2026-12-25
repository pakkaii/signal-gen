"""Text of the saved PDFs -> data/txt/<folder>_<file>.txt (local only).   to_text.py alerts deals   |   to_text.py results"""
import logging, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import pdfplumber
D = pathlib.Path(__file__).resolve().parent / 'data'
def one(f):
    logging.disable(logging.WARNING); o = D / 'txt' / f'{f.parent.name}_{f.stem}.txt'
    if o.exists(): return
    with pdfplumber.open(f) as d: o.write_text('\n'.join(f'#### page {i + 1}\n' + (p.extract_text() or '[no text]') for i, p in enumerate(d.pages)), encoding='utf-8')
if __name__ == '__main__':
    (D / 'txt').mkdir(exist_ok=True)
    with ProcessPoolExecutor(5) as ex: list(ex.map(one, sorted(f for k in sys.argv[1:] for f in (D / k).glob('*.pdf') if '20150616' not in f.name)))
