"""Reads the Hebei wind line of every notice, and Longyuan's Hebei line. Writes data/hebei.csv and data/longyuan.csv (both stay local).
Prints only checks, never a figure. Run after the rules are committed."""
import csv, json, pathlib, re, subprocess
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'; LD = H.parent / 'c_longyuan/data'
def text(f): return subprocess.run(['pdftotext', '-table', str(f), '-'], capture_output=True).stdout.decode('utf-8', 'replace').replace('\u2212', '-').replace('\u2013', '-').replace('\ufffd', '-')
N = r'-?\(?\d[\d,]*\.?\d*\)?'
def nums(s): return [float(x.replace(',', '').replace('(', '-').replace(')', '')) for x in re.findall(N, s)]
hand = json.load(open(H / 'data/hand.json')) if (H / 'data/hand.json').exists() else {}
idx = {i['period']: i for i in json.load(open(D / 'index.json', encoding='utf-8')) if i['kind'] != 'annual'}
R = {}; bad = []
for p, i in sorted(idx.items()):
    if p in hand: R[p] = dict(zip(('mwh', 'yoy', 'ytd', 'ytdyoy'), hand[p])); continue
    L = text(D / i['file']).split('\n')
    a = next((n for n, l in enumerate(L) if re.match(r'\s*Wind power( business| generation)?\s', l, re.I) and len(nums(l)) >= 2), None)
    h = next((l for l in L[a:a + 12] if re.match(r'\s*((Including|Among which|which):?\s*)?Hei?bei', l, re.I)), None) if a is not None else next((l for l in L if re.match(r'\s*(which:)?\s*Hebei\s', l) and len(nums(l)) == 6), None)
    v = nums(h) if h else []
    if len(v) == 2 and p[5:] == '01': v = v + v
    if len(v) == 6: v = [v[0], v[2], v[3], v[5], v[1]]        # notices to early 2020 also print the year-ago figure
    if len(v) not in (4, 5): bad.append((p, len(v), re.sub(r'\d', '#', h or 'no line')[:110].strip())); continue
    R[p] = dict(zip(('mwh', 'yoy', 'ytd', 'ytdyoy'), v))
print('notices', len(idx), 'read', len(R)); [print('  not read:', b) for b in bad]
rows = []; dif = []
for p, r in sorted(R.items()):
    i = idx[p]; y, m = p.split('-'); m = int(m)
    rows.append([p, i['kind'], r['mwh'], r['yoy'], r['ytd'], i['date'], i['link']])
    if i['kind'] == 'quarter' and p >= '2020-09':
        q = [f'{y}-{m-2:02d}', f'{y}-{m-1:02d}']
        if all(x in R for x in q):
            v = r['mwh'] - R[q[0]]['mwh'] - R[q[1]]['mwh']; rows.append([p, 'derived', round(v, 2), '', r['ytd'], i['date'], i['link']])
            dif.append((p, 100 * ((r['ytd'] - R[q[1]]['ytd']) / v - 1)))
        else: print('  no derived month for', p)
with open(D / 'hebei.csv', 'w', newline='', encoding='utf-8') as f: w = csv.writer(f); w.writerow('period,kind,mwh,yoy,ytd,notice_date,link'.split(',')); w.writerows(rows)
M = {r[0]: r[2] for r in rows if r[1] in ('month', 'derived')}
print('derived month against difference of the running totals, % off (over 0.01):', [(p, round(d, 2)) for p, d in dif if abs(d) > .01], 'of', len(dif))
c = []
for p, r in R.items():
    if idx[p]['kind'] == 'month':
        y, m = p.split('-'); b = f'{int(y)-1}-{m}'
        if b in M: c.append((p, round(100 * (r['mwh'] / (1 + r['yoy'] / 100) / M[b] - 1), 2)))
print('year-ago figure implied by the printed growth against the older notice, % off (over 0.05):', [x for x in c if abs(x[1]) > .05], 'of', len(c))
t = []
for p, r in R.items():
    y, m = p.split('-'); b = f'{y}-{int(m)-1:02d}'
    if idx[p]['kind'] == 'month' and int(m) > 1 and b in R: t.append((p, round(100 * ((r['ytd'] - R[b]['ytd']) / r['mwh'] - 1), 2)))
print('month against difference of the running totals, % off (over 0.01):', [x for x in t if abs(x[1]) > .01], 'of', len(t))
q = [(p, round(100 * (r['mwh'] / (1 + r['yoy'] / 100) / R[f'{int(p[:4])-1}{p[4:]}']['mwh'] - 1), 2)) for p, r in R.items() if idx[p]['kind'] == 'quarter' and f'{int(p[:4])-1}{p[4:]}' in R]
print('quarters, same check (over 0.05):', [x for x in q if abs(x[1]) > .05], 'of', len(q))
# ---- Longyuan
LX = {i['period']: i for i in json.load(open(LD / 'index.json', encoding='utf-8')) if i['kind'] == 'monthly' and i['period'] >= '2024-01'}
out = []
for p, i in sorted(LX.items()):
    f = LD / i['file'] if (LD / i['file']).exists() else D / 'longyuan' / f'{p}.pdf'
    if not f.exists(): continue
    ls = [l for l in text(f).split('\n') if re.match(r'\s*Hebei\s', l)]; v = nums(ls[0]) if ls else []
    if len(v) == 4 and p[5:] == '01': v = v[:2] + [0] + v[:2] + [0]
    if len(v) != 6: print('  Longyuan not read:', p, len(v), re.sub(r'\d', '#', ls[0]) if ls else 'no line'); continue
    if abs(100 * (v[0] / v[1] - 1) - v[2]) > .06 or (v[5] and abs(100 * (v[3] / v[4] - 1) - v[5]) > .06): print('  Longyuan growth does not match:', p)
    out.append([p, i['date'], v[0], v[1], v[3], v[4], i['link']])
with open(D / 'longyuan.csv', 'w', newline='', encoding='utf-8') as f: w = csv.writer(f); w.writerow('period,notice_date,hebei_mwh,hebei_yearago,hebei_ytd,hebei_ytd_yearago,link'.split(',')); w.writerows(out)
print('Longyuan months read', len(out), [o[0] for o in out])
import hashlib
json.dump({n: hashlib.sha256((D / n).read_bytes().replace(b'\r\n', b'\n')).hexdigest() for n in ('hebei.csv', 'longyuan.csv')}, open(H / 'fingerprints.json', 'w'), indent=1)
