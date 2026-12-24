"""Independent re-score of the Cross-Harbour test, written from frozen_choices.json (there is no amendment).
Does not import or copy score.py or trio_score.py. Test counts are rebuilt from the raw government files. Run: review.py"""
import calendar, collections, csv, datetime as dt, glob, json, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
day = lambda t: dt.date(int(t[:4]), int(t[4:6]), int(t[6:8]))
idx = lambda s: int(s[:4]) * 2 + int(s[5]) - 1
nam = lambda i: f'{i // 2}H{i % 2 + 1}'
mon = lambda i, k=6: [f'{i // 2}{i % 2 * 6 + j:02d}' for j in range(1, k + 1)]
rev = {idx(r['half']): (float(r['actual']), dt.date.fromisoformat(r['results_date'])) for r in csv.DictReader(open('revenue.csv', encoding='utf8'))}

def weight(t, moto=.4, comb=2, big=2, units=False):
    if 'Written' in t: return 0
    if 'Combined Tests' in t: return (1 if units else comb) if t.endswith('Combined Tests') else 0
    if t.startswith('Motor'): return 1 if units else moto
    if t.startswith(('Private Car', 'Light Goods')): return 1
    if t in ('Goods Vehicle>Medium', 'Articulated Vehicle', 'Private/Public Bus', 'Private/Public Light Bus'): return 1 if units else big
    raise ValueError(t)
RAW = {}
def raw(name):
    if name not in RAW:
        p = 'data/csv/table52.csv' if name == 'today' else f'data/versions/{name}.csv'
        RAW[name] = [(r['YR_MTH'], r['TEST_CENTRE_CODE'], r['TEST_TYPE'], float(r['NO_TEST_CONDUCT'] or 0)) for r in csv.DictReader(open(p, encoding='utf-8-sig')) if r['TEST_CENTRE_CODE'] in ('HKSM', 'NKTDS')]
    return RAW[name]
def table(name, schools=('HKSM', 'NKTDS'), **kw):
    t = collections.defaultdict(float)
    for m, c, ty, n in raw(name):
        if c in schools: t[m] += n * weight(ty, **kw)
    return dict(t)
caps = json.load(open('data/archive_versions.json'))['timestamps']; held = sorted(os.path.basename(f)[:-4] for f in glob.glob('data/versions/*.csv'))
def after(m, lag): y, k = int(m[:4]), int(m[4:]); return dt.date(y, k, calendar.monthrange(y, k)[1]) + dt.timedelta(lag)

def plan(i, lag=62):
    """Last month used, its public date and the file read for a half-year, by the frozen rule."""
    rd = rev[i][1]; want = mon(i, 5 if i % 2 == 0 else 6)[::-1]
    if rd < dt.date(2020, 1, 1): m = next(m for m in want if after(m, lag) < rd); return m, after(m, lag), 'today', None
    last = [c for c in caps if day(c) < rd][-1]; m = want[0]
    if m in table(last):
        first = next(c for c in held if m in table(c)); prev = caps[caps.index(first) - 1]
        assert prev in held and m not in table(prev), (nam(i), first, prev)
        gap = (day(first) - day(prev)).days; return m, min(day(first), after(m, lag)) if gap > 45 else day(first), last, None
    nxt = caps[caps.index(last) + 1]; assert (day(nxt) - day(last)).days > 45; return m, after(m, lag), last, nxt

def run(ratio=2, less=0, lag=62, file=None, **kw):
    out = []
    for i in range(idx('2014H1'), idx('2026H1') + 1):
        m, pub, f, nxt = plan(i, lag); t = dict(table(file or f, **kw))
        if nxt and not file: t[m] = table(nxt, **kw)[m]
        k = int(m[4:]) - i % 2 * 6 - less; T = lambda j, k=6: sum(t[x] for x in mon(j, k)); r = lambda j: rev[j][0] if rev[j][1] <= pub else None
        out.append(dict(q=nam(i), lead=(rev[i][1] - pub).days, act=rev[i][0], form=T(i, k) * T(i - 2) / T(i - 2, k) * sum(r(i - j) for j in range(1, ratio + 1)) / sum(T(i - j) for j in range(1, ratio + 1)),
            S_last=r(i - 1), S_yearago=r(i - 2), S_growth=r(i - 2) * r(i - 1) / r(i - 3), S_avg2y=(r(i - 2) + r(i - 4)) / 2, month=m, pub=pub))
    return out
RIV = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
ms = lambda d, k: abs(d[k] / d['act'] - 1) * 100
avg = lambda ds, k: sum(ms(d, k) for d in ds) / len(ds)
outside = lambda d: not '2020' <= d['q'][:4] <= '2023'
def score(O, name, drop=(), show=True):
    pre = [d for d in O[:-8] if outside(d)]; h = min(RIV, key=lambda k: avg(pre, k)); W = lambda ds: sum(ms(d, 'form') < ms(d, h) and d['lead'] > 0 for d in ds)
    o = [d for d in O if outside(d) and d['q'] not in drop]; l = [d for d in O[-8:] if d['q'] not in drop]; w, n, a, b = W(o), len(o), avg(o, 'form'), avg(o, h)
    v = 'pass' if w / n >= .7 and W(l) >= 5 and a < b and avg(l, 'form') < avg(l, h) else 'caution' if w / n >= .5 and a <= .9 * b else 'skip'
    if show: print(f'{name:50} {w}/{n} {a:.2f} v {b:.2f} | last 8 {W(l)}/{len(l)} {avg(l, "form"):.2f} v {avg(l, h):.2f} | {h} | {v}')
    return w, n
O = run(); his = {r['quarter']: r for r in csv.DictReader(open('out/periods.csv'))}
print('simple forecasts, miss before the last 8 / all outside:', {k: (round(avg([d for d in O[:-8] if outside(d)], k), 2), round(avg([d for d in O if outside(d)], k), 2)) for k in RIV})
print('largest relative gap to out/periods.csv:', max((abs(d[k] / float(his[d['q']][{'act': 'actual'}.get(k, k)]) - 1), d['q'], k) for d in O for k in ['act', 'form'] + RIV), '| dates equal:', all(str(d['pub']) == his[d['q']]['forecast_date'][:10] for d in O), '| leads equal:', all(d['lead'] == int(his[d['q']]['lead']) for d in O), len(O))
score(O, 'frozen form')
for d in O: print(f"   {d['q']} {d['month']} lead {d['lead']} actual {d['act']:.0f} form {d['form']:.0f} ({d['form'] / d['act'] * 100 - 100:+.2f}%) last half ({d['S_last'] / d['act'] * 100 - 100:+.2f}%) {'won' if ms(d, 'form') < ms(d, 'S_last') else ''}{'' if outside(d) else ' (not counted)'}")
print('\nalternatives'); score(O, 'without 2019H2', drop=['2019H2']); score(O, 'without 2026H1 (seen)', drop=['2026H1'])
score(run(schools=('HKSM',)), 'Hong Kong School of Motoring only'); score(run(units=True), 'every test counts 1')
for x in (0, .2, .6, 1): score(run(moto=x), f'motorcycle part {x}')
for x in (1, 1.5, 2.5): score(run(comb=x), f'combined test {x}')
for x in (1, 3): score(run(big=x), f'bus and lorry {x}')
score(run(ratio=1), 'fees per test of last half only'); score(run(less=1), 'one month less'); score(run(file='today'), "today's file for every half")
for x in (56, 75, 85): score(run(lag=x), f'assumed delay {x} days')
w, n = score(O, '', show=False)
for k in (2, 1, -1, -2, -3): print(f'{k:+d} wins: {w + k}/{n} = {(w + k) / n:.0%}', '-> caution' if (w + k) / n >= .5 else '-> skip')
d = next(d for d in O if d['q'] == '2017H1'); print(f"2017H1: the count would have to be {(d['S_last'] / d['form'] - 1) * 100:.3f}% higher to win; margin HK${d['S_last'] - d['form']:.0f} thousand")
T = table('today'); H1 = mon(idx('2017H1'), 5); print('   that is', round((d['S_last'] / d['form'] - 1) * sum(T[m] for m in H1), 1), 'test parts of', round(sum(T[m] for m in H1), 1), 'in January to May 2017')
print('\nrevisions: months whose count differs between a held capture and today, by month:', dict(sorted({m: round((table('today')[m] / v - 1) * 100, 2) for c in held for m, v in table(c).items() if abs(table('today')[m] - v) > .01}.items())))
try:
    import pypdfium2
    bad = []
    for r in csv.DictReader(open('revenue.csv', encoding='utf8')):
        i = idx(r['half']); f = glob.glob(f"data/results/{r['results_date'].replace('-', '')}_*.pdf")[0]
        v = rev[i][0] if i % 2 == 0 else rev[i][0] + rev[i - 1][0]
        t = ' '.join(p.get_textpage().get_text_range() for p in pypdfium2.PdfDocument(f))
        if f'{int(v):,}' not in t: bad.append(r['half'])
    print('own document prints the figure (year for December halves) in', len(rev) - len(bad), 'of', len(rev), '| not readable by script:', bad)
except ImportError: print('no PDF reader')
