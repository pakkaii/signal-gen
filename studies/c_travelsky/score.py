"""TravelSky: forecasts and score. Rules: frozen_choices.json. Written before any figure was read.
Needs revenue.csv and counts.csv (one row per paper: 2015H1 or 2015FY), notice_dates.csv and, if it exists, split.csv.   score.py > out_first.txt"""
import json, pathlib, re, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; nan = np.nan; FZ = json.load(open(H / 'frozen_choices.json', encoding='utf-8'))
R = pd.read_csv(H / 'revenue.csv', parse_dates=['release_date']).set_index('period')     # ait, data_service, logistics, platform (RMB thousand)
C = pd.read_csv(H / 'counts.csv').set_index('period')                                  # million, growth (printed, %)
N = pd.read_csv(H / 'notice_dates.csv', parse_dates=['date']); assert R.index.is_unique and C.index.is_unique
W = pd.read_csv(H / 'split.csv').set_index('period') if (H / 'split.csv').exists() else None      # dom, intl, foreign (million)
CO = pd.read_csv(H / 'company_numbers.csv', parse_dates=['printed']).set_index('half') if (H / 'company_numbers.csv').exists() else pd.DataFrame(columns=['printed', 'value'])
def back(h, n=1): k = 2 * int(h[:4]) + int(h[5]) - 1 - n; return f'{k // 2}H{k % 2 + 1}'
def half(S, h): y = h[:4]; return S.get(h, nan) if h[5] == '1' else S.get(y + 'FY', nan) - S.get(y + 'H1', nan)
def rel(h): return R.release_date.get(h if h[5] == '1' else h[:4] + 'FY', pd.NaT)
AIT = R.ait.to_dict(); NEW = {p: r.ait + r.data_service + r.logistics if pd.notna(r.ait) else r.platform for p, r in R.iterrows()}
def notice(h):
    y, m = int(h[:4]), {'1': 'JUN', '2': 'DEC'}[h[5]]; f = lambda mm, yy: N[N.title.str.contains(rf'-\s*{mm}[A-Z]*\.?\s*{yy}', case=False)]
    k = f(m, y)
    if not len(k): return pd.NaT, 'no notice in the index'
    k = k.iloc[0]
    if (k.date.month, k.date.day) != (12, 31): return k.date, 'dated notice'
    s = re.search(r'/(20\d{6})\d', k.link_not_opened); up = pd.Timestamp(s[1])
    if 0 < (up - k.date).days < 80: return up, 'upload date in the file name'
    j = f('JAN', y + 1).iloc[0]; return j.date, 'date of the next monthly notice'
def growth(S, h, printed):                                                                # this half's count over the same half a year earlier
    y = h[:4]; now, base = half(S, h), None; b = {}
    for p in ([h] if h[5] == '1' else [y + 'H1', y + 'FY']):
        q = str(int(y) - 1) + p[4:]; a, c, g = S.get(p, nan), S.get(q, nan), printed.get(p, nan)
        b[p] = a / (1 + g / 100) if pd.notna(g) and not abs((a / c - 1) * 100 - g) <= .5 else c
        if b[p] != c: ADJ.add((p, round((a / c - 1) * 100, 2), g))
    return now / (b[h] if h[5] == '1' else b[y + 'FY'] - b[y + 'H1'])
ADJ = set(); V, G = C.million.to_dict(), C.growth.to_dict(); rows = []; h = '2010H1'
while h <= '2026H1':
    fd, how = notice(h); new = h >= '2025H2'; T = NEW if new else AIT; act = half(T, h) / 1e3; r = lambda n: half(T if h == '2026H1' and n in (1, 2) else NEW if new else AIT, back(h, n)) / 1e3
    ok = pd.notna(fd) and (rel(h) - fd).days >= 1; g = growth(V, h, G); a, b = back(h, 1), back(h, 3)
    fee = (r(1) / r(3)) / growth(V, a, G); main = r(2) * g
    co = CO[(CO.index == h) & (CO.printed <= fd)] if pd.notna(fd) else CO[:0]
    x = dict(half=h, notice=fd.date() if pd.notna(fd) else '', evidence=how, results=rel(h).date(), lead=(rel(h) - fd).days if pd.notna(fd) else nan, actual=act, bookings_growth=(g - 1) * 100, form=main, F_drift=main * fee, F_half=main * fee ** .5, F_split=nan,
        S_yearago=r(2), S_growth=r(2) * r(1) / r(3), S_growth_same=r(2) * r(2) / r(4), S_last=r(1), S_avg2y=(r(2) + r(4)) / 2, S_company=co.value.iloc[-1] if len(co) else nan)
    if W is not None:
        w = (W.dom + 1.45 * (W.intl + W.foreign)).to_dict(); wg = {p: (W.dom[p] + 1.45 * (W.intl[p] + W.foreign[p])) for p in W.index}
        x['F_split'] = r(2) * half(wg, h) / half(wg, back(h, 2))
    assert not ok or all(rel(back(h, n)) <= fd for n in (1, 2, 3, 4) if pd.notna(rel(back(h, n)))); rows.append(x); h = back(h, -1)
P = pd.DataFrame(rows); S = ['S_yearago', 'S_growth', 'S_growth_same', 'S_last', 'S_avg2y']; F = ['form', 'F_drift', 'F_half', 'F_split']
M = pd.DataFrame({c: (P[c] / P.actual - 1).abs() * 100 for c in F + S + ['S_company']}); out = P.half.isin(FZ['counted']); assert out.sum() == 22 and P.form[out].notna().all() and (P.lead[out] >= 1).all(), P[out & (P.form.isna() | ~(P.lead >= 1))]
hm = {s: round(M[s][out].mean(), 2) for s in S}; HARD = min(hm, key=hm.get); M['S_mix'] = M.S_company.fillna(M[HARD]); last8 = P.index.isin(P.index[out][-8:]); pan = P.half.between('2020H1', '2023H2')
views = {'counted (outside 2020-23)': out, 'last 8 counted': last8, 'counted, not seen before': out & (P.half != '2026H1'), '2010 to 2014': out & (P.half < '2015'), '2015 to 2019': out & P.half.between('2015H1', '2019H2'), '2010 to 2019': out & (P.half < '2020'), '2024 on': out & (P.half > '2024'),
    'dated notice only': out & (P.evidence == 'dated notice'), 'first halves': out & P.half.str.endswith('1'), 'second halves': out & P.half.str.endswith('2'), 'pandemic halves (not counted)': pan, 'every half with a forecast': P.form.notna() & P.actual.notna(), 'halves with the split': out & P.F_split.notna()}
def rec(f, s, k): k = k & M[f].notna() & M[s].notna(); return int((M[f] < M[s])[k].sum()), int(k.sum()), M[f][k].mean(), M[s][k].mean()
print('growth taken from the paper, not from the two levels (period, from levels, printed):', sorted(ADJ)); print(f'\n{out.sum()} counted halves. Average miss of the simple forecasts, %: {hm}; hardest: {HARD}\n')
for s in ['S_mix'] + sorted(S, key=hm.get):
    print(f'== against {s}' + (f' (= {HARD}, or a number the company printed before the forecast date)' if s == 'S_mix' else '') + f'\n{"":32}' + ''.join(f'{f:>24}' for f in F))
    for n, k in views.items(): print(f'{n:32}' + ''.join('{:>6}/{:<3}{:6.2f} v {:5.2f}'.format(*rec(f, s, k)) for f in F))
    print()
w, n, a, b = rec('form', 'S_mix', out); w8, _, a8, b8 = rec('form', 'S_mix', last8)
v = 'meets the bar (recorded as build with caution, see cap)' if w / n >= .7 and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w / n >= .5 else 'skip'
print(f'BAR: won {w}/{n} = {w / n:.0%}, average miss {a:.2f} v {b:.2f} ({a / b - 1:+.0%}); last 8 won {w8}, {a8:.2f} v {b8:.2f} -> {v}')
if W is not None: print('split against the total count (halves won, of, miss split, miss total):', rec('F_split', 'form', out), 'last 8', rec('F_split', 'form', last8))
print('lead days: shortest', P.lead[out].min(), 'median', P.lead[out].median(), 'longest', P.lead[out].max(), P[out].groupby(P.half.str[4:]).lead.agg(['min', 'median', 'max']).to_dict('index'))
rise = np.sign(P.form - P.S_yearago) == np.sign(P.actual - P.S_yearago); print('rise or fall on a year ago called right:', f'{(rise & out).sum()}/{out.sum()}')
e = (P.form / P.actual - 1) * 100; print('average signed error:', {k: round(e[views[k]].mean(), 2) for k in ('counted (outside 2020-23)', '2010 to 2014', '2015 to 2019', '2024 on')})
lo = [(rec('form', 'S_mix', out & (P.index != i)), P.half[i]) for i in P.index[out]]; f = lambda x: (round(x[0][2] / x[0][3], 3), x[1], x[0][:2]); print('leaving one half out: ratio of misses', min(map(f, lo)), 'to', max(map(f, lo)))
t = P[['half', 'notice', 'evidence', 'results', 'lead', 'actual', 'bookings_growth']].copy(); t['actual_growth'] = (P.actual / P.S_yearago - 1) * 100
for c in F + S: t[c + ' %'] = (P[c] / P.actual - 1) * 100
t['counted'] = np.where(out, 'yes', ''); t['won'] = np.where(M.form < M.S_mix, 'yes', ''); print('\n' + t.round(2).to_string(index=False)); P.to_csv(H / 'periods.csv', index=False, float_format='%.6g')
