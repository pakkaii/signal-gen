"""Reads the first-printed figures from the notices into data/printed.csv (stays local). Prints checks only, never a figure.
Guoco: consolidated revenue and the property segment's revenue from outside customers (HK$ m). GuocoLand: revenue (S$ m). Rank: revenue of continuing operations (GBP m). GL: revenue (US$ m)."""
import csv, hashlib, json, pathlib, re, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'; MASK = '--mask' in sys.argv
def lines(f): return [l for l in subprocess.run(['pdftotext', '-table', '-enc', 'UTF-8', str(f), '-'], capture_output=True).stdout.decode('utf-8', 'replace').split('\n') if l.strip()]
N = r'(?<![\w.])\(?\d{1,3}(?:,\d{3})+(?:\.\d+)?\)?|(?<![\w.,])\(?\d+\.\d+\)?|(?<![\w.,])\d+(?![\w.,%])'
def nums(s): return [float(re.sub(r'[(),]', '', x)) for x in re.findall(N, s)]
def shift(p, k): y, q = map(int, p.split('-')); i = y * 12 + q - 1 + 6 * k; return f'{i // 12}-{i % 12 + 1:02d}'
idx = json.load(open(D / 'index.json', encoding='utf-8')); hand = json.load(open(D / 'hand.json')) if (D / 'hand.json').exists() else {}
OUT, PRIOR, bad = {}, {}, []
def put(w, p, m, v, prior=None, src=''):
    OUT[w, p, m] = (v, src); PRIOR[w, p, m] = prior
for i in idx:
    w, p, f = i['who'], i['period'], D / i['file']
    if not f.exists(): bad.append((w, p, 'no file')); continue
    L = lines(f); m = 6 if p.endswith('12') else 12; k = f'{w} {p}'
    if k in hand: v = hand[k]; put(w, p, v.get('months', m), v['value'], v.get('prior'), 'hand'); [put(w, q, 6, x, None, 'hand, comparison column') for q, x in v.get('also', {}).items()]; continue
    if w == 'guoco':
        a = [nums(l) for l in L if re.match(r'\s*(Consolidated revenue|Revenue)\s+(?![a-z&])', l)]; big = [x[-2:] for x in a if len(x) >= 2 and x[-1] > 1e6 and x[-2] > 1e6]
        if len(big) < 2 or any(b != big[0] for b in big): bad.append((w, p, 'consolidated revenue', len(big), len({tuple(b) for b in big})))
        if big: put(w, p, m, big[0][0] / 1e3, big[0][1] / 1e3)
        s = []
        for l in L:
            if re.match(r'\s*Revenue\s*f\s*r\s*o\s*m\s*e\s*x\s*t', l) and re.search(r'\d', l):
                t = re.sub(r'^.*?om\s*ers|^.*?custom\s*ers', '', l); v = nums(t)
                if len(v) < 4 or abs(sum(v[:-1]) - v[-1]) >= 3: v = [float(x.replace(',', '')) for x in re.findall(r'\d{1,3}(?:,\d{3})+', re.sub(r'\s', '', t))]      # December 2010: letters and digits printed apart
                s.append(v)
        ok = [v for v in s if len(v) >= 4 and abs(sum(v[:-1]) - v[-1]) < 3]
        if len(ok) < 2 and len(ok) < len(s) or not ok: bad.append((w, p, 'property segment', len(s), len(ok)))
        if ok and big and abs(ok[0][-1] - big[0][0]) < 3: put('property', p, m, ok[0][1] / 1e3, ok[1][1] / 1e3 if len(ok) > 1 else None)
        else: bad.append((w, p, 'segment total does not meet the group total'))
    else:
        unit = 1e3
        if w == 'rank':           # income statement 'Revenue': before exceptional, exceptional, total, twice; or the 'Statutory revenue' line of the highlights
            x = r'([-\u2013\u2014\u2212]|\(?\d+\.\d\)?)'; ist = [q for q in (re.match(r'\s*Revenue\s+(?:\d{1,2}(?:,\s*\d{1,2})*\s+)?' + r'\s+'.join([x] * 6) + r'\s*$', l) for l in L) if q]
            sta = [n for n in ([float(y) for y in re.findall(r'\d+\.\d(?![\d%])', l)] for l in L if re.match(r'\s*(?:Statutory\s+)?Statutory revenue\s+\S*\d', l)) if len(n) >= 2]
            I = [(float(q[3]), float(q[6])) for q in ist]; S = [(n[0], n[1]) for n in sta]
            if p == '2011-12': c = I[1] if len(I) > 1 else None; m = 6          # twelve-month statement first, then the six months
            elif p == '2012-06': c = S[0] if S else None                      # twelve months to June, not the eighteen months of the statement
            else: c = I[0] if I else S[0] if S else None
            if p == '2011-06': m = 6
            if MASK: print(w, p, 'statement', len(I), 'highlights', len(S), 'agree', None if not (I and S) else abs(I[0][0] - S[0][0]) < .06)
            if not c: bad.append((w, p, 'not read')); continue
            put(w, p, m, *c)
            if p in ('2011-06', '2011-12'): put(w, shift(p, -2), 6, c[1], None, 'comparison column')
            continue
        r = [l for l in L if re.match(r'\s*(Group |Total )?Revenue\s', l) and len(nums(l)) >= 2]
        if not r: bad.append((w, p, 'no line')); continue
        v = nums(re.sub(r'^\s*(Group |Total )?Revenue\s+(\d+(\.\d+)?\s{2,})?', '', re.sub(r'\d+\s*%|\(\d+\)(?![\d,])', '', r[0])))
        if MASK: print(w, p, len(v), re.sub(r'\d', '#', re.sub(r'\s+', ' ', r[0]))[:110])
        if w == 'gl':          # US$ m with one decimal; the half or the year stands before the quarter
            c = [float(x) for x in re.findall(r'(?<![\d.(])\d+\.\d(?![\d%])', r[0])]
            if len(c) not in (2, 4): bad.append((w, p, 'columns', len(c))); continue
            put(w, p, m, c[0], c[1])
        else:
            v = [x for x in v if x >= 1000 or '.' in str(x) and x > 1000]
            c = v[-2:] if len(v) in (2, 4) else None
            if not c: bad.append((w, p, 'columns', len(v))); continue
            put(w, p, m, c[0] / unit, c[1] / unit)
print('values', {w: sum(k[0] == w for k in OUT) for w in ('guoco', 'property', 'guocoland', 'rank', 'gl')}); [print('  check:', b) for b in bad]
off = [(k[0], k[1], f'{100 * abs(PRIOR[k] / OUT[q][0] - 1):.1f}%') for k in OUT if PRIOR[k] and (q := (k[0], shift(k[1], -2), k[2])) in OUT and abs(PRIOR[k] / OUT[q][0] - 1) > .0005]
n = sum(1 for k in OUT if PRIOR[k] and (k[0], shift(k[1], -2), k[2]) in OUT)
print('full year not above its first half:', [(k[0], k[1]) for k in OUT if k[2] == 12 and (q := (k[0], shift(k[1], -1), 6)) in OUT and OUT[k][0] <= OUT[q][0] * 1.2])
print('year-ago column against the older notice: compared', n, '| apart by more than 0.05%:', off)
with open(D / 'printed.csv', 'w', newline='', encoding='utf-8') as f:
    c = csv.writer(f); c.writerow(['who', 'period', 'months', 'value_m', 'yearago_column_m', 'source']); [c.writerow([*k, v[0], PRIOR[k] or '', v[1]]) for k, v in sorted(OUT.items())]
json.dump({'printed.csv': hashlib.sha256((D / 'printed.csv').read_bytes().replace(b'\r\n', b'\n')).hexdigest(), 'eurofxref.zip': hashlib.sha256((D / 'eurofxref.zip').read_bytes()).hexdigest()}, open(H / 'fingerprints.json', 'w'), indent=1)
