"""Independent re-score of the Tan Chong Motor test, written from frozen_choices.json and frozen_amendment.json.
Does not import or copy score.py or trio_score.py. Counts cars again from the raw register files. Run: review.py"""
import csv, datetime as dt, glob, json, os, re
import pandas as pd
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W0 = json.load(open('frozen_choices.json', encoding='utf8'))['weights']
qi = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
qs = lambda i: f'{i // 4}Q{i % 4 + 1}'
qend = lambda i: (dt.date(i // 4 + (i % 4 == 3), (i % 4 * 3 + 3) % 12 + 1, 1) - dt.timedelta(1))
RV = list(csv.DictReader(open('revenue.csv', encoding='utf8'))); rev = {qi(r['quarter']): (float(r['actual']), dt.date.fromisoformat(r['results_date']), r['how'], r['source']) for r in RV}
L = []
for y in range(2011, 2027):
    d = pd.read_csv(f'data/cars_{y}.csv', usecols=['date_reg', 'maker', 'model']) if os.path.exists(f'data/cars_{y}.csv') else pd.read_parquet(f'data/cars_{y}.parquet', columns=['date_reg', 'maker', 'model'])
    d = d[d.maker.isin(['Nissan', 'Renault', 'Infiniti', 'TQ Wuling', 'GAC', 'Subaru'])]; t = pd.to_datetime(d.date_reg)
    L.append(d.assign(q=t.dt.year * 4 + (t.dt.month - 1) // 3, m=(t.dt.month - 1) % 3).groupby(['q', 'm', 'maker', 'model'], observed=True).size().reset_index(name='n'))
CARS = pd.concat(L, ignore_index=True)

def count(brands=('Nissan', 'Renault', 'Infiniti', 'TQ Wuling'), flat=False, power=1, allnissan=False, two=False, extra={}):
    w = {}
    for r in CARS.itertuples():
        if r.maker not in brands or (two and r.m == 2): continue
        v = W0['Nissan'].get(r.model, 1.5 if allnissan else None) if r.maker == 'Nissan' else extra.get(r.maker, W0.get(r.maker))
        if v is None: continue
        w[r.q] = w.get(r.q, 0) + r.n * (1 if flat else v ** power)
    return w
def run(w, share=.75, lag=10, R=None, two=False):
    R = R or {k: v[:2] for k, v in rev.items()}; out = []
    for q in range(qi('2014Q1'), qi('2026Q3') + 1):
        e = qend(q); fd = (e.replace(day=1) - dt.timedelta(1) if two else e) + dt.timedelta(lag); r = lambda k: R[k][0] if k in R and R[k][1] <= fd else None
        v = [r(q - k) for k in (1, 4, 5, 8)]
        if None in v: continue
        l, y, z, y2 = v; out.append(dict(q=qs(q), lead=(R[q][1] - fd).days, act=R[q][0], form=l * (share * w[q] / w[q - 1] + 1 - share), F_plain=l * w[q] / w[q - 1], F_yago=y * (share * w[q] / w[q - 4] + 1 - share),
            S_last=l, S_yearago=y, S_growth=y * l / z, S_avg2y=(y + y2) / 2))
    return out
RIV = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
ms = lambda d, k: abs(d[k] / d['act'] - 1) * 100
avg = lambda ds, k: sum(ms(d, k) for d in ds) / len(ds)
outside = lambda d: not '2020' <= d['q'][:4] <= '2023'
def score(O, name, f='form', drop=(), show=True, ret=False):
    pre = [d for d in O[:-8] if outside(d)]; h = min(RIV, key=lambda k: avg(pre, k)); W = lambda ds: sum(ms(d, f) < ms(d, h) and d['lead'] > 0 for d in ds)
    o = [d for d in O if outside(d) and d['q'] not in drop]; l = [d for d in O[-8:] if d['q'] not in drop]; w, n, a, b = W(o), len(o), avg(o, f), avg(o, h)
    v = 'pass' if w / n >= .7 and W(l) >= 5 and a < b and avg(l, f) < avg(l, h) else 'caution' if w / n >= .5 and a <= .9 * b else 'skip'
    if show: print(f'{name:52} {w}/{n} {a:.2f} v {b:.2f} | last 8 {W(l)}/{len(l)} {avg(l, f):.2f} v {avg(l, h):.2f} | {h} | {v}')
    return w, n
w = count(); O = run(w); reg = {r['quarter']: float(r['W']) for r in csv.DictReader(open('registrations.csv'))}
print('registrations.csv against my count, largest gap:', max(abs(w[qi(q)] - v) for q, v in reg.items()))
his = {r['quarter']: r for r in csv.DictReader(open('out_base/periods.csv'))}
print('largest relative gap to out_base/periods.csv:', max((abs(d[k] / float(his[d['q']][{'act': 'actual'}.get(k, k)]) - 1), d['q'], k) for d in O for k in ['act', 'form', 'F_plain', 'F_yago'] + RIV), '| leads equal:', all(d['lead'] == int(his[d['q']]['lead']) for d in O), len(O), len(his))
print('simple forecasts, miss before the last 8 / all outside:', {k: (round(avg([d for d in O[:-8] if outside(d)], k), 2), round(avg([d for d in O if outside(d)], k), 2)) for k in RIV})
score(O, 'frozen form'); score(O, 'share 1', 'F_plain'); score(run(count(flat=True)), 'every car counts 1'); score(O, 'year ago x growth', 'F_yago')
for d in O:
    if outside(d): print(f"   {d['q']} lead {d['lead']} actual {d['act']:.1f} form {d['form']:.1f} ({d['form'] / d['act'] * 100 - 100:+.1f}%) last quarter ({d['S_last'] / d['act'] * 100 - 100:+.1f}%) {'won' if ms(d, 'form') < ms(d, 'S_last') else ''}")
print('\nalternatives')
tax = ['2015Q1', '2015Q2', '2018Q2', '2018Q3', '2018Q4']; score(O, 'without tax quarters', drop=tax); score(O, 'without 7 quarters seen', drop=['2024Q1', '2025Q1', '2025Q2', '2025Q3', '2026Q1', '2026Q2', '2026Q3'])
score(O, 'without quarters that use the two derived figures', drop=['2015Q1', '2015Q2']); notown = {qs(k) for k, v in rev.items() if v[2] != 'own'}
score(O, 'without quarters not from their own review', drop=notown); score(O, '... nor leaning on one as last quarter', drop=notown | {qs(qi(x) + 1) for x in notown})
score(run(count(brands=('Nissan',))), 'Nissan only'); score(run(count(brands=('Nissan', 'Renault', 'Infiniti'))), 'without TQ Wuling')
score(run(count(brands=('Nissan', 'Renault', 'Infiniti', 'TQ Wuling', 'GAC'), extra={'GAC': 1.5})), 'with GAC (sister company sells, group assembles)')
score(run(count(allnissan=True)), 'unlisted Nissan models at 1.5')
for p in (.5, 1.5): score(run(count(power=p)), f'price weights to the power {p}')
for s in (.3, .5, .6, .65, .7, .8, .85, .9): score(run(w, s), f'share {s}')
score(run(w, lag=30), '30 days after the quarter'); score(run(count(two=True), two=True), 'first two months only')
n_ = score(O, '', show=False)
for k in (1, 2, 3): print(f'{k} fewer wins: {n_[0] - k}/{n_[1]} = {(n_[0] - k) / n_[1]:.0%}', '-> caution' if (n_[0] - k) / n_[1] >= .5 else '-> skip')

print('\nrevenue against the reviews: own = third number on the revenue line (or first where the table puts it first); later = year-ago or quarter-before column')
TX = {os.path.basename(f)[:-4]: open(f, encoding='utf8').read() for f in glob.glob('data/text/*.txt')}
num = lambda s: [float(x.replace(',', '')) for x in re.findall(r'(?<![\d.,%-])\d[\d,]*\.?\d*(?!\d*%)', s)]
tol = lambda a, b: abs(a - b) < .6 if b == int(b) else abs(a - b) < .06
seen = {q: set() for q in rev}
for k, t in TX.items():
    for ln in t.split('\n'):
        if re.match(r'\s*(Total )?[Rr]evenue\b', ln):
            for x in num(ln)[:3]:
                for q, v in rev.items():
                    if tol(v[0], x): seen[q].add(k)
print('  reviews that print each figure in the first three columns:', {qs(q): len(s) for q, s in seen.items()})
print('  never seen there:', [qs(q) for q, s in seen.items() if not s])
# within one table: year to date = sum of single quarters, which proves the columns are single quarters
bad = []; ok = 0
for q, v in rev.items():
    if q % 4 == 0 or v[2] != 'own': continue
    ytd = sum(rev[j][0] for j in range(q - q % 4, q + 1)); t = TX[v[3]]
    hit = any(abs(x - ytd) < 2 for ln in t.split('\n') if re.match(r'\s*(Total )?[Rr]evenue\b', ln) for x in num(ln)); ok += hit; bad += [] if hit else [(qs(q), round(ytd, 1))]
print('  year to date printed in the same review equals the sum of the quarters:', ok, 'of', ok + len(bad), '| not:', bad)
