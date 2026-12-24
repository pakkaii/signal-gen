"""Independent review of the GAC study: rebuilds every forecast from the committed revenue.csv and shares.csv and from cars read again out of
the saved notices (own reader, by the makers' Chinese names; read_units.py and score.py are not imported). Rules: the words of frozen_choices.json.
review.py > out_review.txt"""
import pathlib, re
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, pdfplumber
H = pathlib.Path(__file__).resolve().parent
rev = pd.read_csv(H / 'revenue.csv').set_index('period'); share = pd.read_csv(H / 'shares.csv')
val, day = rev.value.to_dict(), pd.to_datetime(rev.release_date).to_dict()
def back(q, n): return str(pd.Period(q, freq='Q') - n)

# ---- 1. cars, read again from the ruled tables: a row belongs to the maker whose Chinese name is in its first cell
OWN = ['乘用車有限公司', '傳祺', '埃安', '吉奧', '乘用車（杭州）', '啟境']; JV = ['廣汽本田', '廣汽豐田']
n = lambda s: 0. if re.fullmatch(r'[-–—]*', s) else float(s.replace(',', ''))
def read(f):
    got = {}; total = None
    with pdfplumber.open(f) as d: R = [r for p in d.pages for t in p.extract_tables() for r in t]
    for r in R:
        r = [re.sub(r'\s', '', c or '').replace('(', '（').replace(')', '）') for c in r]; v = r[1:]; h = len(v) // 2
        if len(v) not in (10, 12) or not re.fullmatch(r'[-–—]*|[\d,]+', v[h]) or not any(re.search(r'\d', c) for c in v): continue
        s = v[h:]; x = (n(s[h - 3]), n(s[h - 2]))                          # sales half: ..., year to date, a year ago, yearly change
        if r[0].startswith('Total'): total = x; break
        if re.search('[一-鿿]', r[0]) or r[0] == 'Others': got[r[0]] = x
    return got, total
def main():
    Y, V, YP, notice, odd = {}, {}, {}, {}, []
    FILES = sorted((H / 'data/monthly').glob('*.pdf'))
    with ProcessPoolExecutor(8) as ex: READ = list(ex.map(read, FILES))
    for f, (g, tot) in zip(FILES, READ):
        d = pd.Timestamp(f.name[:8]); m = (d.to_period('M') - 1)
        if m.month % 3: continue
        q = str(m.asfreq('Q'))
        own = {k: v for k, v in g.items() if any(o in k for o in OWN) and '比亞迪' not in k}; jv = {k: v for k, v in g.items() if any(o in k for o in JV) and '摩托' not in k}
        if not own: odd.append(f'{q}: no makers in the notice'); continue
        s = sum(v[0] for v in g.values())
        if tot and abs(s - tot[0]) > 1: odd.append(f'{q}: makers read {s:.0f}, printed total {tot[0]:.0f}, names {list(g)}')
        Y[q], YP[q], V[q], notice[q] = sum(v[0] for v in own.values()), sum(v[1] for v in own.values()), sum(v[0] for v in jv.values()), d
    print(len(Y), 'quarter-end notices read again;', odd)
    u = pd.read_csv(H / 'data/units_rows.csv', dtype={'notice': str}); u['q'] = pd.PeriodIndex(u.month, freq='M').asfreq('Q').astype(str); u = u[u.month.str[-2:].isin(['03', '06', '09', '12'])]
    a1 = u[u.maker.isin(['GACMotor', 'Aion', 'Gonow', 'Hangzhou', 'Qijing'])].groupby('q').ytd.sum(); a2 = u[u.maker.isin(['Honda', 'Toyota'])].groupby('q').ytd.sum()
    print('own-brand year-to-date cars, my reading against units_rows.csv: differ in', [q for q in a1.index if Y.get(q) != a1[q]], '; ventures differ in', [q for q in a2.index if V.get(q) != a2[q]])

    def cars(X, q):
        if q.endswith('Q1'): return X.get(q, np.nan)
        return X.get(q, np.nan) - X.get(back(q, 1), np.nan)
    rows = []
    for q in map(str, pd.period_range('2013Q2', '2026Q3', freq='Q')):
        n = cars(Y, q)
        if q not in notice or np.isnan(n): continue
        fd = notice[q]; known = lambda x: val[x] if day[x] <= fd else 1 / 0
        r1, n1, j1 = known(back(q, 1)), cars(Y, back(q, 1)), cars(V, back(q, 1))
        if q == '2016Q1': r1 = (known('2015Q3') + known('2015Q4')) / 2; n1, j1 = ((X['2015Q4'] - X['2015Q2']) / 2 for X in (Y, V))
        s = share[pd.to_datetime(share.public) <= fd]; a = s.passenger.iloc[-1] / s.total.iloc[-1] if len(s) else 1.
        ya, ya2, r5 = known(back(q, 4)), known(back(q, 8)), known(back(q, 5)); l1 = known(back(q, 1)); l4 = [known(back(q, i)) for i in (1, 2, 3, 4)]; l8 = [known(back(q, i)) for i in (5, 6, 7, 8)]
        rows.append(dict(quarter=q, actual=val[q], lead=(day[q] - fd).days, a=a, form=r1 * (a * n / n1 + 1 - a), F_all=r1 * n / n1, F_venture=r1 * (a * n / n1 + (1 - a) * cars(V, q) / j1),
                         S_last=l1, S_yearago=ya, S_growth=ya * l1 / r5, S_avg2y=(ya + ya2) / 2,
                         x_avg4=np.mean(l4), x_half_growth=ya * (1 + (l1 / r5 - 1) / 2), x_year_growth=ya * sum(l4) / sum(l8), x_mix=(l1 + ya) / 2, x_cars_unweighted_yoy=ya * n / cars(YP, q) if n and cars(YP, q) > 0 else np.nan))
    P = pd.DataFrame(rows); yr = P.quarter.str[:4].astype(int); out = ~yr.between(2020, 2023); last8 = P.index >= len(P) - 8
    E = pd.DataFrame({c: (P[c] / P.actual - 1) * 100 for c in P.columns if c[:2] in ('S_', 'F_', 'x_') or c == 'form'}); A = E.abs()

    # ---- 2. against the committed output
    T = {}
    for l in (H / 'out_first.txt').read_text(encoding='utf-8').split('\n'):
        m = re.match(r'\s*(\d{4}Q\d)\s+\S+\s+\S+\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', l)
        if m: T[m[1]] = [float(x) for x in m.groups()[1:]]
    bad = [r.quarter for r in P.itertuples() if r.quarter not in T or max(abs(r.lead - T[r.quarter][0]), abs(r.actual - T[r.quarter][1]), abs(r.form - T[r.quarter][3]), abs(r.S_growth - T[r.quarter][4])) > .011]
    print(len(P), 'quarters rebuilt,', len(T), 'in out_first.txt; differing (lead, actual, forecast or rival):', bad)
    hard = A.loc[out, ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']].mean(); H1 = hard.idxmin(); print('average miss of the four named rivals, outside:', hard.round(2).to_dict(), '-> hardest', H1)
    def rec(k, f='form', s=H1): return f'{int((A[f] < A[s])[k].sum())}/{int((k & A[f].notna() & A[s].notna()).sum())}  {A[f][k].mean():.2f} v {A[s][k].mean():.2f}  ratio {A[f][k].mean() / A[s][k].mean():.2f}'
    V8 = pd.Series(last8, index=P.index)
    for n, k in {'outside 2020-23': out, 'last 8': V8, 'outside, before the last 8': out & ~V8, '2013 to 2015': out & (yr < 2016), '2016 to 2019': yr.between(2016, 2019), '2024 on': yr > 2023, 'all': yr > 0, 'without half-seen 2026Q1 and Q2': out & ~P.quarter.isin(['2026Q1', '2026Q2']), 'last 6 without them': V8 & ~P.quarter.isin(['2026Q1', '2026Q2'])}.items(): print(f'{n:34}{rec(k)}')
    for f in ('F_all', 'F_venture'): print(f'{f:34}{rec(out, f)}')
    for s in ('S_last', 'S_yearago', 'S_avg2y'): print(f'form v {s:27}{rec(out, "form", s)}   last 8: {rec(V8, "form", s)}')
    w, n = int((A.form < A[H1])[out].sum()), int(out.sum()); w8 = int((A.form < A[H1])[V8].sum()); a, b = A.form[out].mean(), A[H1][out].mean()
    print('VERDICT BAR:', w, 'of', n, f'({w / n:.0%}; needs {int(np.ceil(.7 * n))}), last 8', w8, '(needs 5), miss', f'{a:.2f} v {b:.2f} ({1 - a / b:.0%} smaller), shortest lead {P.lead.min()} days ->',
          'too few quarters' if n < 12 else 'worth building' if w >= .7 * n and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w >= .5 * n else 'skip')

    # ---- 3. fragility and rivals not named
    print('\nrivals not named in the frozen file (hindsight, for information): outside / last 8')
    for s in [c for c in P if c.startswith('x_')]: print(f'  {s:24}{rec(out, "form", s)}   last 8: {rec(V8, "form", s)}')
    gain = (A[H1] - A.form)[out].sort_values(ascending=False); print('largest gains over the rival (points):', [(P.quarter[i], round(v, 1)) for i, v in gain.head(6).items()]); print('largest losses:', [(P.quarter[i], round(v, 1)) for i, v in gain.tail(6).items()])
    for k in range(1, 7):
        keep = out & ~P.index.isin(gain.index[:k]); r = A.form[keep].mean() / A[H1][keep].mean(); ww = int((A.form < A[H1])[keep].sum()); print(f'  without the {k} best quarters: {ww}/{int(keep.sum())}, ratio {r:.2f}', '-> caution' if r <= .9 and ww >= .5 * keep.sum() else '-> skip')
    g = np.random.default_rng(7); ix = np.array(P.index[out]); s = [(lambda j: A.form[j].mean() / A[H1][j].mean())(g.choice(ix, len(ix))) for _ in range(5000)]; print('drawing the quarters again at random: ratio of misses, middle 90%', np.round(np.percentile(s, [5, 95]), 2), '; share of draws at or under 0.90:', round(np.mean(np.array(s) <= .9), 2))
    print('misses over 15%:', [(P.quarter[i], round(E.form[i], 1)) for i in P.index[A.form > 15]])
    r = P.actual / P.quarter.map(lambda q: cars(Y, q)) * 1000; print('revenue per own-brand car (RMB thousand), last 12:', dict(zip(P.quarter.tail(12), r.tail(12).round(0))), '; average change a quarter', f'{(r / r.shift() - 1).abs().mean():.0%}')

    # ---- 4. the other two carmakers
    for nm, p in (('Great Wall', '../c_hk_trio/out_gwm/periods.csv'), ('Geely', '../c_hk_four/out_geely/periods.csv')):
        o = pd.read_csv(H / p).set_index('quarter'); j = [q for q in P.quarter if q in o.index and 'H' not in q]; x = P.set_index('quarter').loc[j]; e1, e2 = x.form / x.actual - 1, o.form[j] / o.actual[j] - 1
        won1, won2 = (A.form < A[H1]).set_axis(P.quarter)[j], (o.form[j] / o.actual[j] - 1).abs() < (o.S_growth[j] / o.actual[j] - 1).abs()
        print(nm, len(j), 'shared quarters: correlation of the signed misses', round(np.corrcoef(e1, e2)[0, 1], 2), '; same result (won or lost, both against year ago x growth) in', int((won1 == won2).sum()), '; both lost', [q for q in j if not won1[q] and not won2[q]][-8:])
    # ---- 5. revenue and dates against Quartr (typed from its table and pages, 25 December 2026). op = 营业收入, which leaves out interest and fees (1 to 2% of the total); tot = the total itself
    QT = {'2013H': 8247.265, '2013Q3': 4184.504, '2013Y': 18824.199, '2014Q1': 4750.407, '2014H': 10766.397, '2014Q3': 4877.795, '2014Y': 22375.934, '2015Q1': 5395.315, '2015H': 11449.667, '2015Q3': 7504.145, '2015Y': 29418.223,
          '2016Q1': 10144.338, '2016H': 21429.106, '2016Q3': 12958.099, '2016Y': 49417.676, '2017Q1': 16884.710, '2017Q3': 16865.986, '2017Y': 71574.939, '2018Q1': 19453.976, '2018H': 37200.307, '2018Q3': 16308.101, '2018Y': 72379.779,
          '2019Q3': 14679.674, '2019Y': 59704.322, '2020Q3': 17507.110, '2020Y': 63156.985, '2021Y': 75675.765, '2022Y': 110006.437, '2023H': 61911.005, '2023Y': 129706.167, '2024Y': 107783.807, '2025H': 42610.941, '2025N': 66928.658, '2025Y': 96542.390, '2026H': 46500.339, '2026N': 75155.601}
    QO = {'2019Q1': 14256.049, '2020Q1': 10765.459, '2021Q1': 15889.501, '2025Q1': 19649.566, '2025Q3': 24106.135, '2026Q1': 20039.138, '2026Q3': 28423.332}
    def mine(k):
        y, p = k[:4], k[4:]; v = [val[f'{y}Q{i}'] for i in range(1, 5) if f'{y}Q{i}' in val]; return val[k] if p[0] == 'Q' else sum(v[:{'H': 2, 'N': 3, 'Y': 4}[p]])
    bad = {k: (round(mine(k), 2), v) for k, v in QT.items() if abs(mine(k) - v) > .02}; print(f'\nQuartr: {len(QT)} printed totals compared, differing: {bad}'); print('share of revenue outside 营业收入 (should be a small plus):', {k: f'{mine(k) / v - 1:.2%}' for k, v in QO.items()})
    QD = dict(zip('2013Q2 2013Q3 2013Q4 2014Q1 2014Q2 2014Q3 2014Q4 2015Q1 2015Q2 2015Q3 2015Q4 2016Q1 2016Q2 2016Q3 2016Q4 2017Q1 2017Q2 2017Q3 2017Q4 2018Q1 2018Q2 2018Q3 2018Q4 2019Q1 2019Q2 2019Q3 2019Q4 2020Q1 2020Q2 2020Q3 2020Q4 2021Q1 2021Q2 2021Q4 2022Q2 2022Q4 2023Q2 2023Q4 2024Q2 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2 2026Q3'.split(),
        '2013-08-29 2013-10-30 2014-03-27 2014-04-28 2014-08-26 2014-10-28 2015-03-26 2015-04-27 2015-08-28 2015-10-30 2016-03-28 2016-04-27 2016-08-26 2016-10-29 2017-03-31 2017-04-28 2017-08-23 2017-10-26 2018-03-29 2018-04-26 2018-08-24 2018-10-29 2019-03-30 2019-04-29 2019-08-30 2019-10-29 2020-03-31 2020-04-28 2020-08-28 2020-10-29 2021-03-25 2021-04-29 2021-08-30 2022-03-30 2022-08-30 2023-03-29 2023-08-25 2024-03-28 2024-08-30 2025-03-28 2025-04-25 2025-08-29 2025-10-24 2026-03-27 2026-04-29 2026-08-28 2026-10-30'.split()))
    print(len(QD), 'results dates compared with Quartr; differing (file, Quartr):', {q: (str(day[q].date()), d) for q, d in QD.items() if str(day[q].date()) != d})
    print('\n' + P.assign(**{'form %': E.form, 'rival %': E[H1], 'won': np.where(A.form < A[H1], 'yes', '')})[['quarter', 'lead', 'actual', 'form', H1, 'form %', 'rival %', 'won']].round(2).to_string(index=False))


if __name__ == '__main__': main()
