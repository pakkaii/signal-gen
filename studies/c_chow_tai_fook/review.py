"""Independent review of the Chow Tai Fook test. Own code: reads the saved HKEX texts (data/txt), not the study's tables; the tables are only compared at the end.
review.py > out_review.txt   (growth rates are never printed: they stay local)"""
import csv, glob, itertools, pathlib, re
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; T = H / 'data/txt'; num = lambda s: float(s.replace(',', '')); MON = {'MARCH': 3, 'JUNE': 6, 'SEPTEMBER': 9, 'DECEMBER': 12}
def prev(h, n=1): k = 2 * int(h[:4]) + (h[5:] == '09') - n; return f'{k // 2}-{"09" if k % 2 else "03"}'
# ---------- 1. revenue, re-read from the segment note (or, before 2015, the line under "External sales") of every results paper
cum, first = {}, {}
for f in sorted(T.glob('results_*.txt')):
    d = pd.Timestamp(f.name[8:16]); L = f.read_text(encoding='utf-8').split('\n')
    tot = next([num(x) for x in re.findall(r'\d{1,3}(?:,\d{3})+\.\d', l)][:2] for l in L if re.match(r'Revenue( 營業額)? \d ', l) and len(re.findall(r'\d{1,3}(?:,\d{3})+\.\d', l)) >= 2)
    seg = None
    for l in L:
        v = [num(x) for x in re.findall(r'(?<![\d.])\d[\d,]*\.\d', l)]
        if re.match(r'Segment ?/ ?group revenue', l, re.I) and len(v) >= 6: c = v[::2]; m = c[:2] if len(c) == 4 else c[:3][:2] if len(c) == 5 else c[:1]; assert abs(sum(c[:-1]) - c[-1]) < .11; seg = (sum(m), c[-1] - sum(m)); break
        if len(v) in (4, 5) and v[-1] == v[-2] == tot[0] and abs(sum(v[:-2]) - v[-1]) < .11: seg = (sum(v[:-3]), v[-3]); break
    if seg is None:                                                       # November 2015: the note is split over lines; use the wording and tables of the review section
        t = ' '.join(L); g = re.search(r'Mainland China[^.]{0,60}HK\$([\d,]+\.\d) million', t); o = next(v for l in L if l.startswith('Total ') for v in [[num(x) for x in re.findall(r'\d[\d,]*\.\d', l)]] if len(v) >= 3 and v[1] == 12308.2); seg = (tot[0] - o[2], o[2])
    cum[d] = (tot[0], *seg)
R = {}
for d, (t, m, o) in cum.items():
    if d.month == 11: R[f'{d.year}-09'] = (t, m, o, d)
    else:
        a = R.get(f'{d.year - 1}-09'); R[f'{d.year}-03'] = tuple(x - y for x, y in zip((t, m, o), a[:3])) + (d,) if a else (56571.1 - 23874.5, 32016.4 - 13371.4, 24554.7 - 10503.1, pd.Timestamp('2012-11-29'))
R['2011-09'] = (23874.5, 13371.4, 10503.1, pd.Timestamp('2012-11-29'))       # comparative in the paper of 29 November 2012, looked up below
assert '13,371.4 10,503.1 23,874.5' in next(T.glob('results_20121129*')).read_text(encoding='utf-8')
S = pd.read_csv(H / 'revenue.csv').set_index('half'); bad = [(h, c) for h in S.index for i, c in enumerate(('value', 'mainland', 'other')) if abs(R[h][i] - S.loc[h, c]) > .06] + [(h, 'date') for h in S.index if str(R[h][3].date()) != S.release_date[h]]
print(f'1. Revenue: {len(S)} halves x 3 figures and dates re-read; differences from revenue.csv:', bad or 'none')
# ---------- 2. growth rates, re-read from each update
G, seen, hashes = {}, 0, set()
for f in sorted(T.glob('updates_*.txt')):
    t = f.read_text(encoding='utf-8'); seen += 1; hashes.add(re.sub(r'\s+', '', t)); m = re.search(r'THREE MONTHS ENDED \d+ (\w+) (\d{4})', t); L = t.split('\n')
    if not m: continue
    q = pd.Period(f'{m[2]}-{MON[m[1]]:02d}', 'M').asfreq('Q')
    if q in G: continue
    key = 'Revenue growth' if any(l.startswith('Revenue growth') for l in L) else 'RSV'; row = [l for l in L if re.match(r'Revenue growth|Retail Sales Value.{0,18}growth|RSV growth', l)]
    pct = lambda l: [(-1 if re.search(r'[-–(]', a) else 1) * float(b) for a, b in re.findall(r'(\(|[-–+])?(\d+(?:\.\d)?)%', re.split('growth', l, maxsplit=1)[1])]
    v = [pct(l) for l in row]; flat = re.sub(r'\s+', ' ', t)
    two = next((x for x in v if len(x) == 2), None) or v[0][:2]; grp = next((x[-1] for x in v if len(x) in (1, 3)), np.nan)
    G[q] = dict(date=pd.Timestamp(f.name[8:16]), kind='rev' if key[0:3] == 'Rev' else 'rsv', ml=two[0], ot=two[1], gr=grp, basis='local' if re.search(r'functional ?currenc', flat) else 'hkd' if 'current exchange rates' in flat else 'not said', same='Same Store' in row[0])
print(f'2. Updates: {seen} files, {len(hashes)} different; {len(G)} quarters read. Row used is total retail sales value or revenue, never same-store:', not any(g['same'] for g in G.values()))
g2 = pd.read_csv(H / 'data/growth.csv'); g2.index = pd.PeriodIndex(g2.quarter, freq='Q'); same = lambda a, b: (a == b) or (np.isnan(a) and np.isnan(b))
d2 = [(str(q), c) for q in g2.index for c, k in (('ml', 'ml'), ('other', 'ot'), ('group', 'gr')) if not same(float(g2.loc[q, c]), float(G[q][k]))] + [(str(q), 'date') for q in g2.index if str(G[q]['date'].date()) != g2.notice[q]]
print('   differences from the study\'s local table:', d2 or 'none', '| basis:', pd.Series([G[q]['basis'] for q in g2.index]).value_counts().to_dict(), '| not said:', [str(q) for q in g2.index if G[q]['basis'] == 'not said'])
# ---------- 3. forecasts
X = pd.read_csv(H / 'data/eurofxref-hist.zip', parse_dates=['Date']).set_index('Date').sort_index(); X = X.HKD / X.CNY
fx = lambda q: X[q.start_time:q.end_time].mean(); tax = lambda m: .17 if m < pd.Period('2018-05', 'M') else .16 if m < pd.Period('2019-04', 'M') else .13
def vat(q): return np.mean([(1 + tax(m - 12)) / (1 + tax(m)) for m in pd.period_range(q.start_time, q.end_time, freq='M')])
def qs(h): e = pd.Period(h, 'M').asfreq('Q'); return e - 1, e
def main(h, old='hkd'):
    b = R[prev(h, 2)]; k = [vat(q) * (fx(q) / fx(q - 4) if G[q]['basis'] == 'local' or (old == 'local' and G[q]['basis'] == 'not said') else 1) if G[q]['kind'] == 'rsv' else 1 for q in qs(h)]
    return b[1] * np.mean([(1 + G[q]['ml'] / 100) * c for q, c in zip(qs(h), k)]) + b[2] * np.mean([1 + G[q]['ot'] / 100 for q in qs(h)])
def group(h, only=None): b = R[prev(h, 2)]; r = [G[q]['gr'] / 100 if G[q]['gr'] == G[q]['gr'] else (b[1] * G[q]['ml'] + b[2] * G[q]['ot']) / b[0] / 100 for q in qs(h)]; return b[0] * (1 + (np.mean(r) if only is None else r[only]))
hs = [h for h in sorted(R) if h >= '2013-09']; v = lambda h, n: R[prev(h, n)][0]; A = pd.Series({h: R[h][0] for h in hs})
F = pd.DataFrame({h: dict(main=main(h), S_last=v(h, 1), S_yearago=v(h, 2), S_growth=v(h, 2) * v(h, 1) / v(h, 3), S_avg2y=(v(h, 2) + v(h, 4)) / 2, till_plain=group(h), till_first_quarter_only=group(h, 0), carried=main(h) * v(h, 1) / main(prev(h)) if h > '2013-09' else np.nan, old_currency=main(h, 'local')) for h in hs}).T
CO = {'2019-09': 1 + 0 / 100, '2024-09': 1 - .20}; F['company'] = pd.Series({h: v(h, 2) * g for h, g in CO.items()}); F.loc[['2013-09', '2014-03'], 'company'] = [group('2013-09'), group('2014-03')]
yr = v('2020-03', 2) + v('2020-03', 3); F.loc['2020-03', 'company'] = yr * .88 - v('2020-03', 1)
M = F.div(A, axis=0).sub(1).abs() * 100; P = pd.read_csv(H / 'periods.csv').set_index('half')
print('3. Largest difference from the study\'s periods.csv, per cent:', {a: round(float((F[a] / P[b] - 1).abs().max() * 100), 4) for a, b in dict(main='form', S_last='S_last', S_yearago='S_yearago', S_growth='S_growth', S_avg2y='S_avg2y', till_plain='F_plain', carried='F_drift', company='S_company').items()})
C = [h for h in hs if '2014-09' <= h <= '2019-09' or h >= '2024-09']
def mixed(r): return M.company.fillna(M[r])
def word(w, n, a, b, w8): return 'worth building' if n >= 12 and w / n >= .7 and w8 >= 5 and a < b else 'caution' if a <= .9 * b and w / n >= .5 else 'skip'
def tally(rival, H_=None, f='main'):
    H_ = H_ or C; r = rival[H_]; e = M[f][H_]; w = e < r; w8 = int(w.iloc[-8:].sum()); a, b = e.mean(), r.mean(); n = len(H_); return f'{int(w.sum()):>2}/{n} ({w.mean():.0%}), {a:.2f} v {b:.2f}, last 8 {w8} -> {word(w.sum(), n, a, b, w8)}; one win fewer (in the last 8) -> {word(w.sum() - 1, n, a, b, w8 - 1)}'
S4 = ['S_avg2y', 'S_yearago', 'S_growth', 'S_last']
print('\n16 counted halves, main form against'); [print(f'   {s:26}', tally(M[s])) for s in S4 + ['till_plain', 'till_first_quarter_only', 'carried']]
print('company number where printed, otherwise'); [print(f'   {s:26}', tally(mixed(s))) for s in S4 + ['till_plain']]
print('   the best of all four simple forecasts and the company number, half by half (hindsight, no rule asks for it):', tally(pd.concat([M[S4], M.company], axis=1).min(axis=1)))
print('all 27 halves:', tally(M.S_avg2y, hs), '| with company numbers:', tally(mixed('S_avg2y'), hs)); last = hs[-8:]; print('last 8 of the calendar:', tally(M.S_avg2y, last), '| with company numbers:', tally(mixed('S_avg2y'), last))
print('\nWhich halves count (rival = company number where printed, otherwise average of two years; hardest checked in each set)')
old = ['2013-09', '2014-03']; m24 = ['2024-03']
for n, s in {'as frozen': C, 'March 2024 in (it ends outside 2020 to 2023)': C + m24, 'September 2013 and March 2014 in': C + old, 'all three in': C + old + m24, 'without the two half-seen': [h for h in C if h not in ('2025-09', '2026-09')], 'March 2024 in, without the half-seen': [h for h in C + m24 if h not in ('2025-09', '2026-09')]}.items():
    s = sorted(s); hard = min(S4, key=lambda k: M[k][s].mean()); print(f'   {n:46} A {hard}: {tally(M[hard], s)}\n{"":50}B: {tally(mixed(hard), s)}')
q = pd.Period('2012Q2', 'Q'), pd.Period('2012Q4', 'Q'); r12 = R['2011-09'][0] * (1 + G[q[0]]['gr'] / 100) / R['2012-09'][0] - 1; r13 = R['2012-03'][0] * (1 + G[q[1]]['gr'] / 100) / R['2013-03'][0] - 1
print(f'   halves with one quarter of growth only, applied to the whole half: September 2012 {r12:+.1%} (a year ago {R["2011-09"][0] / R["2012-09"][0] - 1:+.1%}; that base was not yet in print), March 2013 {r13:+.1%} (a year ago {R["2012-03"][0] / R["2013-03"][0] - 1:+.1%}): both lost')
print('\nChoices'); print('   the six quarters whose currency basis is not said, read as local currency:', tally(mixed('S_avg2y'), f='old_currency'), '| against the simple forecast', tally(M.S_avg2y, f='old_currency'))
a = R['2019-09'][0]; b = R['2018-09']; print('   September 2019, other company numbers of the same evening: by region (low teens, high-teens drop)', f'{(b[1] * 1.12 + b[2] * .82) / a - 1:+.2%}; gold-loan loss HK$800m to 1,000m called about 3% of revenue: {900 / .03 / a - 1:+.2%}; flat {b[0] / a - 1:+.2%}; ours {F["main"]["2019-09"] / a - 1:+.2%}')
print('   September 2024, by the edges of the 18% to 22% range:', [f'{v("2024-09", 2) * k / A["2024-09"] - 1:+.2%}' for k in (.82, .78)], f'ours {F["main"]["2024-09"] / A["2024-09"] - 1:+.2%}')
d = (mixed('S_avg2y') - M.main)[C]; print('   closest wins, points:', d[d > 0].nsmallest(3).round(2).to_dict(), '| losses:', d[d < 0].round(2).to_dict())
g = np.random.default_rng(7); B = mixed('S_avg2y')[C].values
for s in (.005, .01, .015, .02): w = np.abs(F['main'][C].values * (1 + g.normal(0, s, (20000, 16))) / A[C].values - 1) * 100 < B; print(f'   {s:.1%} random error: both bars with company numbers hold in {np.mean((w.sum(1) >= 12) & (w[:, -8:].sum(1) >= 5)):.0%} of 20,000 trials')
e = (F.main / A - 1) * 100; print('   signed error, last 8 of the calendar:', e[last].round(1).to_dict())
# ---------- 4. early disclosure
print('\n4. Updates with a sentence on the group\'s revenue, 2014 on:', sorted({f.name[8:16] for f in T.glob('updates_*.txt') for l in f.read_text(encoding='utf-8').split('\n') if f.name[8:12] >= '2014' and f.name[8:16] > '20140409' and re.search(r'(unaudited revenue|^Revenue (de|in)crease|Group.s revenue|^Revenue growth)', l)}))
