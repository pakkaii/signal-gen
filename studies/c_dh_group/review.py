"""Independent rescoring of the DH Group test. Written from frozen_choices.json and frozen_amendment.json, without importing or copying score.py or trio_score.py.
Run from this folder: python -X utf8 review.py"""
import csv, datetime as dt, io, pathlib, re, subprocess
import openpyxl
H = pathlib.Path(__file__).resolve().parent
rd = lambda f: {r['quarter']: r for r in csv.DictReader(open(H / f, encoding='utf8'))}
QS = [f'{y}Q{q}' for y in range(2015, 2027) for q in range(1, 5)]
back = lambda q, n: QS[QS.index(q) - n]
mean = lambda x: sum(x) / len(x)
RIV = ['last', 'yearago', 'growth', 'avg2y']

def build(what='svc', N=None):
    R, N = rd('revenue.csv'), N or rd('notices.csv'); out = []
    fig = lambda q: {'svc': float(R[q]['fin']) + float(R[q]['prop']), 'fin': float(R[q]['fin']), 'total': float(R[q]['total'])}[what]
    for q in QS[QS.index('2018Q1'):QS.index('2026Q3') + 1]:
        if q == '2022Q1': continue
        n = {k: (float(v) if re.fullmatch(r'-?[\d.]+', v) else v) for k, v in N[q].items()}; f = n['date']; l = back(q, 1)
        v = lambda x: fig(x) if R[x]['public'] <= f else None
        assert R[l]['public'] <= f < R[q]['public'], q
        fin, it, prop = (float(R[l][k]) for k in ('fin', 'italy', 'prop'))
        loans = (it * n['it_t'] / n['it_l'] if it else 0) + (fin - it) * (n['hu_t'] + n['pl_t']) / (n['hu_l'] + n['pl_l'])
        pr = prop * n['net_t'] / n['net_l']; rest = float(R[l]['total']) - fin - prop
        form = {'svc': loans + pr, 'fin': loans, 'total': loans + pr + rest}[what]
        a, b, c, d = v(l), v(back(q, 4)), v(back(q, 5)), v(back(q, 8)); allg = lambda x: n['hu_' + x] + n['pl_' + x] + n['it_' + x]
        out.append(dict(q=q, f=f, res=R[q]['public'], act=fig(q), form=form, plain=a * allg('t') / allg('l'), last=a, yearago=b, growth=b * a / c, avg2y=(b + d) / 2))
    return out
miss = lambda r, c: abs(r[c] / r['act'] - 1) * 100
out_ = lambda T: [r for r in T if not '2020' <= r['q'][:4] <= '2023']
def cmp(T, s, c='form'): w = sum(miss(r, c) < miss(r, s) for r in T); return f'{w:>2} of {len(T)}, {mean([miss(r, c) for r in T]):.2f} v {mean([miss(r, s) for r in T]):.2f}'
def line(name, T, c='form'): print(f'{name:48} last quarter {cmp(T, "last", c):26} | growth {cmp(T, "growth", c)}')

def inputs():
    R, N = rd('revenue.csv'), rd('notices.csv'); bad = []; ok = 0
    for q, n in N.items():
        t = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(H / f'data/measures/{q}.bin'), '-'], capture_output=True).stdout.decode('utf8', 'replace')
        num = set(); S = re.sub(r'[\u00a0]', ' ', t)
        for m in re.finditer(r'(?<![\d.,])\d{1,3}(?:[ .,]\d{3})+(?!\d)|(?<!\d)\d+[.,]\d+|(?<!\d)\d+(?!\d)', S):
            x = m.group(0); num.add(float(re.sub(r'\D', '', x)) if re.fullmatch(r'\d{1,3}(?:[ .,]\d{3})+', x) else float(x.replace(',', '.'))); num.add(float(x.split()[0].replace(',', '.')) if ' ' in x else -1)
        for k in [a + b for a in ('hu_', 'pl_', 'it_') for b in ('t', 'l', 'y')]:
            v = float(n[k])
            if v and not (v in num or round(v * 1000) in num): bad.append((q, k, v))
            else: ok += 1
        for x in re.findall(r'[\d.]+', n['net_parts']):
            if float(x) not in num: bad.append((q, 'commission', x))
            else: ok += 1
    print('   notice numbers found in the notice text:', ok, '; not found:', bad)
    bad = []; ok = 0
    for q, r in R.items():
        if q < '2017Q1': continue
        f = H / f'data/annex/{q}.bin'; cells = []
        if f.read_bytes()[:2] == b'PK':
            for ws in openpyxl.load_workbook(io.BytesIO(f.read_bytes()), data_only=True): cells += [float(c) for row in ws.iter_rows(values_only=True) for c in row if isinstance(c, (int, float))]
        else:
            t = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(H / f'data/report/{q}.bin'), '-'], capture_output=True).stdout.decode('utf8', 'replace')
            cells = [float(x.replace(' ', '').replace(',', '.')) for x in re.findall(r'-?\d{1,3}(?: \d{3})*,\d', t)]
        for k in ('fin', 'prop', 'total', 'franchise', 'own', 'related'):
            if not r[k] or (k == 'prop' and r['own']): continue
            v = float(r[k])
            if any(abs(c - v) < .06 or abs(c / 1000 - v) < .06 for c in cells): ok += 1
            else: bad.append((q, k, v))
    print('   revenue numbers found in the workbook or report:', ok, '; not found:', bad)
    s = [q for q, r in R.items() if r['own'] and abs(sum(float(r[k]) for k in ('franchise', 'own', 'related')) - float(r['prop'])) > .05]; print('   quarters where the three old segments do not add up to property services:', s)

    ok = 0; bad = []
    for r in csv.DictReader(open(H / 'italy_revenue.csv', encoding='utf8')):
        t = re.sub('[\u00a0 ,.]', '', subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(H / f"data/report/{r['quarter']}.bin"), '-'], capture_output=True).stdout.decode('utf8', 'replace')); v = f"{float(r['italy']):.1f}".replace('.', '')
        if v in t and abs(float(R[r['quarter']]['italy']) - float(r['italy'])) < .06: ok += 1
        else: bad.append(r['quarter'])
    print('   Italian revenue found in the report:', ok, '; not found:', bad)
    print('   quarters where the parts do not add up to group revenue:', [q for q, r in R.items() if abs(sum(float(r[k] or 0) for k in ('fin', 'prop', 'invest', 'other')) - float(r['total'])) > .2], 'of', len(R))

if __name__ == '__main__':
    T = build(); O = {r['quarter']: r for r in csv.DictReader(open(H / 'out_svc/periods.csv'))}
    print('1. Largest relative difference from the study:', {a: f"{max(abs(r[a] / float(O[r['q']][b]) - 1) for r in T):.0e}" for a, b in dict(act='actual', form='form', plain='F_plain', last='S_last', yearago='S_yearago', growth='S_growth', avg2y='S_avg2y').items()}, '; same quarters', [r['q'] for r in T] == list(O))
    X, E = out_(T), T[-8:]; pre = [r for r in X if r not in E]
    for n, D in (('before the last 8 (the frozen pick)', pre), ('all 19', X)): m = {s: round(mean([miss(r, s) for r in D]), 2) for s in RIV}; print('  ', n, len(D), m, '-> hardest', min(m, key=m.get))
    line('outside 2020 to 2023', X); line('last 8', E); line('2020 to 2023', [r for r in T if r not in X]); line('before 2020', [r for r in X if r['q'] < '2020']); line('2024 on', [r for r in X if r['q'] > '2024'])
    line('plain loan count', X, 'plain')
    d = [(dt.date.fromisoformat(r['res']) - dt.date.fromisoformat(r['f'])).days for r in T]; print('   lead: shortest', min(d), 'middle', sorted(d)[len(d) // 2])
    for s in ('last', 'growth'): print('   nearest calls against', s, [(r['q'], round(miss(r, s) - miss(r, 'form'), 1)) for r in sorted(X, key=lambda r: abs(miss(r, s) - miss(r, 'form')))[:5]])
    print('2. Inputs'); inputs()
    print('3. Fragility'); line('without 2018Q4 and 2019Q1', [r for r in X if r['q'] not in ('2018Q4', '2019Q1')]); line('without 2026Q3', [r for r in X if r['q'] != '2026Q3']); line('without 2025Q1', [r for r in X if r['q'] != '2025Q1'])
    N = rd('notices.csv'); N['2026Q2'] = dict(N['2026Q2'], net_t='4366'); line('Polish commission of 2026Q2 as corrected later', out_(build(N=N)))
    for f in (.98, 1.02): line(f'every forecast x {f}', [dict(r, form=r['form'] * f) for r in X])
    print('4. Flat sales: the same form on other figures')
    for w, n in (('total', 'whole group revenue'), ('fin', 'loan broking alone')): Y = build(w); line(n, out_(Y)); line('   2024 on', [r for r in Y if r['q'] > '2024']); line('   last 8', Y[-8:])
