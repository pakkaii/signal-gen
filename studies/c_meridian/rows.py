"""Puts OCR words back into rows. rows.py name [--mask]"""
import sys, re, pathlib
D = pathlib.Path(__file__).resolve().parent / 'data' / 'ocr'
def rows(n):
    w = [l.split('\t') for l in open(D / (n + '.txt'), encoding='utf-8-sig').read().split('\n') if l.count('\t') >= 4]
    w = sorted((float(y) + float(h) / 2, float(x), float(h), t) for x, y, _, h, t in w); out = []
    for y, x, h, t in w:
        if out and abs(out[-1][0] - y) < 9: out[-1][1].append((x, t))
        else: out.append([y, [(x, t)]])
    return [' '.join(t for _, t in sorted(r)) for _, r in out]
if __name__ == '__main__':
    for r in rows(sys.argv[1]): print(re.sub(r'\d', '#', r) if '--mask' in sys.argv else r)
