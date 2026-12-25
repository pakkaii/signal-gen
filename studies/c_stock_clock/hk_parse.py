"""Reads sales, cost of sales, gross profit and stock (this period, comparison) from each announcement -> data/hk/raw.csv (local only). Check: sales - cost = gross profit (or loss).
Run: python hk_parse.py [firm]. Files already in raw.csv with a passed check are skipped."""
import sys, re, glob, os, pandas as pd, pypdfium2 as pdfium, pdfplumber
sys.stdout.reconfigure(encoding='utf-8')
L = {'rev': r'^\W*(revenue|turnover|revenues|total revenue)\b', 'cost': r'^\W*(cost of (goods sold|sales|goods|revenue)|costs of sales)\b', 'gp': r'^\W*gross (profit|\(loss\)|loss)', 'inv': r'^\W*(inventor(y|ies))\b'}
NUM = re.compile(r'\(?\d{1,3}(?:[,，]\s?\d{3})+\)?|\(?\d{4,}\)?')
DEC = {0x0d: ',', **{c: chr(c + 31) for c in range(0x11, 0x1b)}}       # some Jiangnan papers use a font whose characters are stored 31 places too low
def lines(p, how):
    if how == 'shifted':
        d = pdfium.PdfDocument(p)
        for i in range(min(len(d), 30)):
            for l in d[i].get_textpage().get_text_range().replace('\r\n', '\n').split('\n'):
                n = l.translate(DEC); w = re.match(r'[^\x11-\x1a\d]*(?:\d[A-Z][^\x11-\x1a\d]*)?', l)[0]; yield i + 1, n.strip()
                yield i + 1, ''.join(chr(ord(c) + 31) if 0x20 < ord(c) < 0x60 else c for c in w).strip() + ' ' + n[len(w):]
    elif how == 'pdfium':
        d = pdfium.PdfDocument(p)
        for i in range(min(len(d), 30)): yield from ((i + 1, l.strip()) for l in d[i].get_textpage().get_text_range().replace('\r', '').split('\n'))
    else:
        with pdfplumber.open(p) as d:
            for i, g in enumerate(d.pages[:25]):
                for l in (g.extract_text() or '').split('\n'):
                    if how == 'doubled': l = ' '.join(w[::2] if len(w) % 2 == 0 and w[::2] == w[1::2] else w for w in l.split(' '))   # overprinted type: each character comes twice
                    yield i + 1, l.strip()
def read(p, how):
    o = {}; T = list(lines(p, how))
    for j, (pg, l) in enumerate(T):
        for k, r in L.items():
            if k in o or not re.match(r, l, re.I): continue
            n = [int(re.sub(r'[^\d]', '', x)) for x in NUM.findall(l)]
            n = [x for x in n if x > (19999 if k == 'gp' else 99999)]
            if len(n) >= 2: o[k] = n[0]; o[k + '0'] = n[1]; o[k + '_p'] = pg
    if 'gp' not in o and 'cost' in o and 'rev' in o:                     # gross profit without a label: look for sales - cost as a number of its own
        A = {int(re.sub(r'[^\d]', '', x)) for _, l in T for x in NUM.findall(l)}
        if {o['rev'] - o['cost'], o['rev0'] - o['cost0']} <= A: o['gp'], o['gp0'] = o['rev'] - o['cost'], o['rev0'] - o['cost0']
    o['ok'] = all(k in o for k in L) and abs(abs(o['rev'] - o['cost']) - o['gp']) < 3 and abs(abs(o['rev0'] - o['cost0']) - o['gp0']) < 3; o['how'] = how
    head = ' '.join(l for pg, l in T if pg <= 1); m = re.search(r'(for the .{0,40}?(ended|period).{0,60}?(19|20)\d\d)', head, re.I); o['title'] = m[1][:110] if m else ''
    return o
out = 'data/hk/raw.csv'; old = pd.read_csv(out) if os.path.exists(out) else pd.DataFrame(columns=['file', 'ok']); done = set(old[old.ok == True].file); R = old[old.ok == True].to_dict('records')
for p in sorted(glob.glob(f"data/hk/pdf/{sys.argv[1] if len(sys.argv) > 1 else ''}*.pdf")):
    f = os.path.basename(p)
    if f in done: continue
    try:
        o = read(p, 'pdfium')
        if not o['ok']:
            for h in ('shifted', 'plumber', 'doubled'):
                q = read(p, h); o = q if q['ok'] or len(q) > len(o) else o
                if o['ok']: break
    except Exception as e: o = dict(ok=False, title=repr(e)[:80])
    o['file'] = f; R.append(o)
    if not o['ok']: print('CHECK', f, {k: v for k, v in o.items() if k != 'file'})
pd.DataFrame(R).sort_values('file').to_csv(out, index=False); print(len(R), 'files,', sum(bool(r['ok']) for r in R), 'pass sales - cost = gross profit')
