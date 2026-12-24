"""Numbers printed on the loan chart and the network-commission chart of each notice, one block per quarter column.
charts.py QUARTER...  -> prints, for each chart, the columns left to right with their labels top to bottom."""
import sys, re, pdfplumber
def nums(pg, x1, y0, y1):
    ws = [w for w in pg.extract_words(x_tolerance=1.5, y_tolerance=2, keep_blank_chars=False) if w['x1'] < x1 and y0 < w['top'] < y1]
    ws.sort(key=lambda w: (round(w['top']), w['x0'])); out = []
    for w in ws:
        t = w['text']
        if out and abs(out[-1]['top'] - w['top']) < 2 and 0 <= w['x0'] - out[-1]['x1'] < 5 and re.fullmatch(r'\d{1,2}', out[-1]['text']) and re.fullmatch(r'\d{3}([.,]\d+)?', t): out[-1]['text'] += t; out[-1]['x1'] = w['x1']; continue
        out.append(dict(text=t, x0=w['x0'], x1=w['x1'], top=w['top']))
    return out
def chart(q, key):
    pdf = pdfplumber.open(f'data/measures/{q}.bin')
    for i, pg in enumerate(pdf.pages, 1):
        t = pg.extract_text() or ''
        if key not in t or i < 3 or 'Tartalomjegyz' in t: continue
        n = nums(pg, pg.width, 0, pg.height); lab = [w for w in n if re.fullmatch(r"(20\d\d ?)?\.? ?[1-4]?Q[1-4]?|20\d\d\.?Q[1-4]|Q[1-4]", w['text'])]
        yield i, pg, n, lab
if __name__ == '__main__':
    for q in sys.argv[1:]:
        for key in ['Közvetített hitelállomány alakulása', 'Teljes hálózatra jutó']:
            for i, pg, n, lab in chart(q, key):
                print(f'## {q} p{i} {key[:22]} width {pg.width:.0f}; labels', [(w['text'], round(w['x0']), round(w['top'])) for w in lab][:8])
                num = [w for w in n if re.fullmatch(r'[\d.,]+', w['text']) and w['x1'] < pg.width * .62]
                for w in sorted(num, key=lambda w: (w['top'], w['x0'])): print(f"({w['x0']:.0f},{w['top']:.0f}) {w['text']}", end='  ')
                print()
