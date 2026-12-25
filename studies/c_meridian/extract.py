"""The last two columns (6 months to December / 12 months to June, this year and last) of the New Zealand table in each December and June report
-> data/lines_auto.csv (local). Text PDFs by word position; image PDFs from Windows' text reader (ocr.ps1)."""
import re, csv, sys, pathlib, logging, pdfplumber
from rows import rows as ocr_rows
logging.disable(logging.WARNING)
D = pathlib.Path(__file__).resolve().parent / 'data'
KEYS = [('ret', r'^Retail contracted (electricity )?sales volume'), ('ret_p', r'^Average retail contracted sales price'), ('nzas', r'^NZAS sales volume'),
        ('deriv', r'^(Sell side derivative|Financial contract sales) volumes?'), ('whs_p', r'^(Wholesale contracted sales average price|(Avg\.|Average) wholesale)'),
        ('ret_supply', r'^Retail customer supply volumes?'), ('cost_retail', r'^Cost to supply retail'), ('cost_whs', r'^Cost to supply wholesale'), ('cost_fin', r'^Cost of financial contracts'),
        ('bess', r'^BESS supply'), ('cost_bess', r'^Cost to supply BESS'), ('dr', r'^Demand response payments'),
        ('hydro', r'^Hydro generation vol'), ('wind', r'^Wind generation vol'), ('gen', r'^Total generation vol'), ('gen_p', r'^Average generation price'),
        ('acq', r'^(Acquired generation volume|Hedging volume)'), ('acq_cost', r'^(Cost of acquired generation|Hedging cost)'), ('acq_spot', r'^(Acquired generation revenue|Hedging spot revenue)'),
        ('closeouts', r'^Future contract close'), ('supply', r'^Contracted sales supply vol'), ('cost_all', r'^Cost to supply contracted')]
def norm(t):
    """digits split by letter-spacing are joined again when they sit close together"""
    t = re.sub(r'([a-z])\s(?=[a-z]\b)', r'\1', t); return t
def text_rows(f):
    with pdfplumber.open(D / 'mor' / (f + '.pdf')) as d:
        for i, p in enumerate(d.pages, 1):
            t = p.extract_text() or ''
            if i < 8: continue
            out = []
            for c in sorted((c for c in p.chars), key=lambda c: (c['top'] + c['bottom']) / 2):
                y = (c['top'] + c['bottom']) / 2
                if out and abs(out[-1][0] - y) < 3.2: out[-1][1].append(c)
                else: out.append([y, [c]])
            for y, cs in out:
                cs.sort(key=lambda c: c['x0']); s = ''; prev = None
                for c in cs:
                    if c['text'].isspace(): continue
                    if prev is not None:
                        gap = c['x0'] - prev['x1']; s += '   ' if gap > 9 else ' ' if gap > 1.4 else ''
                    s += c['text']; prev = c
                yield i, s
def nums(tail):
    tail = re.sub(r'(?<=[\d,.$-]) (?=[\d,.])', '', tail)      # letter-spaced digits
    v = []
    for m in re.finditer(r'(?<!\S)(\(?-?\$?\(?-?[\d,]*\.?\d+\)?|-)(?!\S)', tail):
        x = m[1]
        if x == '-': v.append(0.0); continue
        neg = '-' in x or '(' in x; v.append((-1 if neg else 1) * float(re.sub(r'[^\d.]', '', x)))
    return v
if __name__ == '__main__':
    show = '--show' in sys.argv; out = []
    for f in sorted((D / 'mor').glob('m_*.pdf')):
        n = f.stem
        if n[4:6] not in ('12', '06'): continue
        rs = list(text_rows(n)); src = 'text'
        if not any('generation' in s for _, s in rs):
            rs = [(int(o.stem[-2:]), re.sub(r"(?<=\d)['.,] ?(?=\d{3}\b)", ',', s)) for o in sorted((D / 'ocr').glob(n + '_p*.txt')) for s in ocr_rows(o.stem)]; src = 'ocr'
        got = {}
        aus = False
        for pg, s in rs:
            if re.match(r'(AUSTRALIA|Australian? ?(contracted sales|generation)?)\s*$', s.strip(), re.I): aus = True
            if re.match(r'New Zealand|NEW ZEALAND|Monthly operating information', s.strip()): aus = False
            for k, pat in KEYS:
                m = re.match(pat, re.sub(r'\s+', ' ', s))
                if k in got or not m or aus: continue
                q = re.sub(r'^.*?\((?:GWh|GWH|\$/MWh|\$/MWH|\$NZ/MWh|\$m|\$M|\$NZ ?m|\$NZm)\)', '', re.sub(r'^\D*?\d?\s*(?=\()', '', s), count=1) if '(' in s else s
                v = nums(q)
                if len(v) == 6: got[k] = (v[-2], v[-1], len(v), pg)
        out.append((n, src, got))
        if show:
            print('==', n, src); print('   ', {k: v[:3] for k, v in got.items()}); print('    missing', [k for k, _ in KEYS if k not in got])
    with open(D / 'lines_auto.csv', 'w', newline='', encoding='utf-8') as h:
        w = csv.writer(h); w.writerow(['report', 'source', 'line', 'this_year', 'last_year', 'values_in_row', 'page'])
        for n, src, g in out:
            for k, v in g.items(): w.writerow([n, src, k, *v])
