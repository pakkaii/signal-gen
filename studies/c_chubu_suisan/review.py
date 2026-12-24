"""Independent rescoring of the Chubu Suisan test. Written from frozen_choices.json, without importing or copying score.py or trio_score.py.
Reads the city's files straight from data/ and prints no count. Run from this folder: python -X utf8 review.py"""
import csv, datetime as dt, hashlib, json, pathlib, re, subprocess, unicodedata
import openpyxl
H = pathlib.Path(__file__).resolve().parent; day = dt.date.fromisoformat; mean = lambda x: sum(x) / len(x)
nk = lambda v: re.sub(r'\s+', '', unicodedata.normalize('NFKC', str(v or '')))

def city():
    """(year, month) -> yen of the company at the main market, from the raw files."""
    Y = {}; col = lambda ws, r: next(c.column for c in ws[r] if '中部水産' in nk(c.value))
    for f in sorted((H / 'data/city').glob('y*.xlsx')):
        ws = openpyxl.load_workbook(f, data_only=True).worksheets[0]; c = col(ws, 5); y = int(f.stem[1:])
        for r in range(7, ws.max_row + 1):
            m = re.fullmatch(r'(\d+)月', nk(ws.cell(r, 1).value) or nk(ws.cell(r, 2).value))
            if m: Y[y, int(m[1])] = ws.cell(r, c + 1).value if nk(ws.cell(7, c + 1).value) == '金額' else sum(ws.cell(r + 1, c + i).value or 0 for i in range(4))
    for f in sorted((H / 'data/city').glob('m2026*.xlsx')):
        ws = openpyxl.load_workbook(f, data_only=True).worksheets[0]; Y[2026, int(f.stem[5:])] = ws.cell(7, col(ws, 5)).value
    return Y
Y = city(); QS = [f'{y}Q{q}' for y in range(2013, 2027) for q in range(1, 5)]; back = lambda q, n: QS[QS.index(q) - n]
V = {q: sum(Y[int(q[:4]), 3 * int(q[5]) - i] for i in (2, 1, 0)) / 1e6 for q in QS if all((int(q[:4]), 3 * int(q[5]) - i) in Y for i in (2, 1, 0))}
D = [dict(r, fy=int(r['fy']), span=int(r['span']), value=float(r['value'])) for r in csv.DictReader(open(H / 'printed.csv', encoding='utf8'))]
X = {r['quarter']: r for r in csv.DictReader(open(H / 'dates.csv', encoding='utf8'))}
def fresh(fy, span, f, item='sales'):
    d = [r for r in D if (r['fy'], r['span'], r['item']) == (fy, span, item) and r['date'] <= f]; return max(enumerate(d), key=lambda t: (t[1]['date'], t[0]))[1] if d else None
val = lambda *a: (lambda r: r['value'] if r else None)(fresh(*a))
where = lambda q: (int(q[:4]), 12) if q[5] == '1' else (int(q[:4]) + 1, 3 * (int(q[5]) - 1))
def quarter(q, f): fy, s = where(q); a = val(fy, s, f); return a if s == 3 else a - val(fy, s - 3, f)
def link(f):
    r = max([x for x in (fresh(2022, s, f, 'old_basis') for s in (3, 6, 9, 12)) if x], key=lambda x: x['date'], default=None)
    if r: return val(2022, r['span'], r['date']) / r['value']
    a, g, y = val(2022, 12, f, 'forecast'), val(2022, 12, f, 'forecast_growth'), val(2021, 12, f); return a / (1 + g / 100) / y if a and g is not None and y else 1.
RIV = ['last', 'yearago', 'growth', 'avg2y', 'shape']
def build(late=None, usebreak=True):
    out = []
    for q in QS[QS.index('2015Q4'):QS.index('2026Q3') + 1]:
        end = dt.date(int(q[:4]) + (q[5] == '4'), 3 * int(q[5]) % 12 + 1, 1) - dt.timedelta(1); f = str(end + dt.timedelta(late)) if late else X[q]['forecast_date']
        fy, s = where(q); pr = min((r for r in D if (r['fy'], r['span'], r['item']) == (fy, s, 'sales')), key=lambda r: r['date']); act = pr['value'] - (0 if s == 3 else val(fy, s - 3, pr['date']))
        assert f < X[q]['results_date'] <= pr['date'], (q, f); b = link(f) if q >= '2021Q2' and usebreak else 1.
        a = lambda k: quarter(k, f) * (b if q >= '2021Q2' and k < '2021Q2' else 1.); L, A, A2, L4 = back(q, 1), back(q, 4), back(q, 8), back(q, 5); n = {6: 1, 9: 2, 12: 3, 3: 0}[s]; ly = [back(q, 4 + n - i) for i in range(4)]
        yr, hf = val(fy, 12, f, 'forecast'), val(fy, 6, f, 'forecast')
        out.append(dict(q=q, f=f, res=X[q]['results_date'], act=act, form=V[q] * a(A) / V[A], F_last=V[q] * a(L) / V[L], F_four=V[q] * sum(a(back(q, i)) for i in (1, 2, 3, 4)) / sum(V[back(q, i)] for i in (1, 2, 3, 4)),
                        F_drift=V[q] * a(A) / V[A] * (a(L) / V[L]) / (a(L4) / V[L4]), last=a(L), yearago=a(A), growth=a(A) * a(L) / a(L4), avg2y=(a(A) + a(A2)) / 2, shape=yr * a(A) / sum(map(a, ly)) if yr else None,
                        guid=yr - val(fy, 9, f) if s == 12 and yr else hf - val(fy, 3, f) if s == 6 and hf else None))
    return out
miss = lambda r, c: abs(r[c] / r['act'] - 1) * 100
outside = lambda T: [r for r in T if not '2020' <= r['q'][:4] <= '2023']
wins = lambda T, s, c='form': sum(miss(r, c) < miss(r, s) for r in T)
def line(n, T, s='avg2y', c='form'): print(f'   {n:52} {wins(T, s, c):>2} of {len(T)}, {mean([miss(r, c) for r in T]):.2f} v {mean([miss(r, s) for r in T]):.2f}')
def documents():
    """Every typed company figure looked for in the text of the document it is credited to."""
    ok = 0; bad = []
    for r in D:
        f = list((H / 'data/co').glob(f"*_{re.search(r'(\d+).html', r['source'])[1]}_*.pdf"))[0]; t = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(f), '-'], capture_output=True).stdout.decode('utf8', 'replace')
        assert f.name[:10] == r['date'], (f.name, r['date'])
        v = r['value']; s = f'{abs(v):,.0f}' if r['item'] != 'forecast_growth' else str(abs(v))
        if s in t: ok += 1
        else: bad.append((r['date'], r['fy'], r['span'], r['item'], v))
    print('   company figures found in the document they are credited to:', ok, '; not found (first page is a picture; read by eye):', bad)

if __name__ == '__main__':
    fp = json.load(open(H / 'city_fingerprints.json')); g = [k for k, h in fp.items() if hashlib.sha256((H / 'data' / ('' if k.endswith('csv') else 'city') / k).read_bytes()).hexdigest() != h]; print('1. City files that no longer match their fingerprint:', g, 'of', len(fp))
    loc = {tuple(map(int, r['month'].split('-'))): float(r['yen']) for r in csv.DictReader(open(H / 'data/city_yen.csv'))}; print('   months where my reading of the raw files differs from the working table:', [k for k in loc if k not in Y or abs(loc[k] - Y[k]) > 2], 'of', len(loc))
    T = build(); O = {r['quarter']: r for r in csv.DictReader(open(H / 'out/periods.csv'))}; nm = dict(act='actual', form='form', F_last='F_last', F_four='F_four', F_drift='F_drift', **{s: 'S_' + s for s in RIV + ['guid']})
    print('   largest relative difference from the study:', {a: f"{max([abs(r[a] / float(O[r['q']][b]) - 1) for r in T if r[a] and O[r['q']][b]] or [0]):.0e}" for a, b in nm.items()}, '; same quarters', [r['q'] for r in T] == list(O), '; same gaps', all(bool(r[a]) == bool(O[r['q']][b]) for r in T for a, b in nm.items()))
    X_, E = outside(T), T[-8:]; pre = [r for r in X_ if r not in E]
    for n, d in (('before the last 8 (the frozen pick)', pre), ('all outside 2020 to 2023', X_)): m = {s: round(mean([miss(r, s) for r in d]), 2) if all(r[s] for r in d) else None for s in RIV}; print('  ', n, len(d), m)
    line('outside 2020 to 2023', X_); line('last 8', E); line('2020 to 2023', [r for r in T if r not in X_]); line('before 2020', [r for r in X_ if r['q'] < '2020']); line('before 2020, drift version', [r for r in X_ if r['q'] < '2020'], c='F_drift'); line('2024 on', [r for r in X_ if r['q'] > '2024'])
    G = [r for r in X_ if r['guid']]; line('quarters pinned by a company forecast: form v company', G, 'guid'); print('   there the two-year average misses by', round(mean([miss(r, 'avg2y') for r in G]), 2))
    for c in ('F_last', 'F_four', 'F_drift'): line(c, X_, c=c)
    for s in RIV: line('against ' + s, X_, s)
    print('2. Documents'); documents()
    print('3. Forecast date'); d = [(day(r['res']) - day(r['f'])).days for r in T]; print('   lead: shortest', min(d), 'middle', sorted(d)[len(d) // 2], 'longest', max(d))
    for k in (15, 20, 30, 35, 36): line(f'every forecast {k} days after the quarter', outside(build(k)))
    print('4. Fragility'); line('without the 2024 inquiry quarters', [r for r in X_ if r['q'] not in ('2023Q4', '2024Q1')]); Z = [r for r in X_ if r['q'] != '2024Q1']; line('   the same against a year ago (harder there by a hair)', Z, 'yearago'); print('      miss smaller by', round((1 - mean([miss(r, 'form') for r in Z]) / mean([miss(r, 'yearago') for r in Z])) * 100, 1), '% there; caution needs 10%'); line('without the four quarters seen beforehand', [r for r in X_ if r['q'] not in ('2023Q2', '2024Q2', '2025Q1', '2026Q2')])
    line('2020 to 2023 with no link for the April 2021 break', [r for r in build(usebreak=False) if '2020' <= r['q'][:4] <= '2023'])
    e = sorted(X_, key=lambda r: miss(r, 'form'))[:-3]; line('leaving out the three worst misses of the form', e); print('      those three:', [(r['q'], round(miss(r, 'form'), 1)) for r in X_ if r not in e])
    print('   losses nearest to a win:', [(r['q'], round(miss(r, 'form') - miss(r, 'avg2y'), 1)) for r in sorted(X_, key=lambda r: miss(r, 'form') - miss(r, 'avg2y')) if miss(r, 'form') > miss(r, 'avg2y')][:8])
    for f in (.97, .98, .99, 1.01): line(f'every forecast x {f}', [dict(r, form=r['form'] * f) for r in X_])
