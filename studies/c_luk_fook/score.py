"""Luk Fook and Chow Sang Sang: half-year gross margin from the age of the gold stock. Rules: frozen_choices.json. Written before any figure was put in a table.
Needs raw.csv (one row per results paper), updates.csv, company_numbers.csv, data/gold.csv.   score.py > out_first.txt"""
import pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; nan = np.nan
R = pd.read_csv(H / 'raw.csv', parse_dates=['released']).set_index(['company', 'period', 'months']).sort_index(); assert R.index.is_unique
U = pd.read_csv(H / 'updates.csv', parse_dates=['printed']).set_index('quarter')       # quarter end YYYY-MM, printed, gold, fixed (same-store growth, %)
N = pd.read_csv(H / 'company_numbers.csv', parse_dates=['printed'])                     # company, half, printed, margin
G = pd.read_csv(H / 'data/gold.csv'); G.index = pd.PeriodIndex(G.month, freq='M')
END1 = {'lf': '09', 'css': '06'}                                                        # month in which the first half ends
def back(h, n=1): return str(pd.Period(h, 'M') - 6 * n)
def have(c, h, m): return (c, h, m) in R.index
def raw(c, h, col, m): return R.at[(c, h, m), col] if have(c, h, m) else nan
def half(c, h, col):                                                                    # value of one half; second half = year less first half
    return raw(c, h, col, 6) if h[5:] == END1[c] else raw(c, h, col, 12) - raw(c, back(h), col, 6)
def stand(c, h, col): return raw(c, h, col, 6 if h[5:] == END1[c] else 12)              # a level or a share, as printed in that paper
def rel(c, h): return R.at[(c, h, 6 if h[5:] == END1[c] else 12), 'released'] if have(c, h, 6 if h[5:] == END1[c] else 12) else pd.NaT
def gm(c, h): return half(c, h, 'gross_profit') / half(c, h, 'revenue') * 100
def months(h): e = pd.Period(h, 'M'); return pd.period_range(e - 5, e, freq='M')
def clock(h, D, cur):
    p = G[cur]; a = min(1, 30.4 / D); c = np.empty(len(p)); c[0] = p.iloc[0]
    for i in range(1, len(p)): c[i] = c[i - 1] + a * (p.iloc[i] - c[i - 1])
    return pd.Series(c, p.index)[months(h)].mean() / p[months(h)].mean()
def K(h, D, w): return w * clock(h, D, 'cny') + (1 - w) * clock(h, D, 'hkd')
def jump(h, w): e = pd.Period(h, 'M'); f = lambda c: (G[c][e] - G[c][e - 6]) / G[c][months(h)].mean(); return w * f('cny') + (1 - w) * f('hkd')
def first(*x): return next((float(i) for i in x if pd.notna(i)), nan)
def days(c, b):
    cost = half(c, b, 'revenue') - half(c, b, 'gross_profit') - (first(half(c, b, 'bullion_rev'), 0) if c == 'css' else 0)
    return first(stand(c, b, 'gold_days'), (stand(c, b, 'inventories') + stand(c, back(b), 'inventories')) / 2 / cost * 182.5)
def lfshare(day):                                                                       # Luk Fook's latest printed gold share of sales
    x = R.loc['lf']; x = x[(x.released <= day) & x.gold_share.notna()].sort_values('released'); return x.gold_share.iloc[-1] / 100 if len(x) else .7
def base(c, b, day):                                                                    # gold share of revenue, gold margin, fixed-price margin of half b
    s, mg, mf = nan, gm(c, b) / 100, nan
    if c == 'lf':
        s = first(half(c, b, 'gold_sales') / half(c, b, 'revenue'), stand(c, b, 'gold_share') / 100, lfshare(day))
        g = [half(c, b, 'gold_gp') / half(c, b, 'gold_sales'), stand(c, b, 'gold_margin') / 100]; f = [half(c, b, 'fixed_gp') / half(c, b, 'fixed_sales'), stand(c, b, 'fixed_margin') / 100]
        if pd.notna(first(*g)) and pd.notna(first(*f)): mg, mf = first(*g), first(*f)
    else:
        rt, ml = half(c, b, 'retail_rev'), half(c, b, 'mainland_rev'); a, k = stand(c, b, 'ml_gold_mix'), stand(c, b, 'hk_gold_mix')
        mix = (a * ml + k * (rt - ml)) / rt / 100 if pd.notna(a) and pd.notna(k) else first(a / 100, lfshare(day)); s = rt / half(c, b, 'revenue') * mix
    return s, mg, mf
def newshare(h, day):                                                                   # Luk Fook: gold share of revenue from the same half a year ago x same-store growth by product
    y = back(h, 2); q = [str(pd.Period(h, 'M') - 3), h]; sg, sf = half('lf', y, 'gold_sales'), half('lf', y, 'fixed_sales')
    if not all(i in U.index and U.printed[i] <= day for i in q) or pd.isna(sg + sf): return nan
    g, f = sg * (1 + np.mean([U.gold[i] for i in q]) / 100), sf * (1 + np.mean([U.fixed[i] for i in q]) / 100); return g / (g + f)
def hedge(c, b):
    if c == 'lf': return 0.
    x = R.loc[c]; x = x[(x.released <= rel(c, b)) & x.hedge_pct.notna()].sort_values('released'); return x.hedge_pct.iloc[-1] / 100 if len(x) else stand(c, b, 'bullion_loans') / stand(c, b, 'inventories')
def formula(c, h, day, D=None, mix=True, b=None):
    l = back(h); b = b or l; D = D or days(c, l); w = half(c, l, 'mainland_rev') / half(c, l, 'revenue'); s, mg, mf = base(c, b, day); Kb, Kh = K(b, D, w), K(h, D, w); k = (1 - mg) / Kb
    s2 = newshare(h, day) * (1 - first(half(c, b, 'licence_rev'), 0) / half(c, b, 'revenue')) if mix and c == 'lf' and pd.notna(mf) else nan
    S = first(s2, s); x = gm(c, b) - 100 * S * k * (Kh - Kb) + (100 * (S - s) * (mg - mf) if pd.notna(s2) else 0)
    return x - 100 * hedge(c, l) * s * k * D / 182.5 * (jump(h, w) - jump(b, w)), dict(D=D, w=w, S=s, S_new=S, m_gold=mg, K_last=Kb, K_now=Kh, hedge=hedge(c, l))
def pch(h): return G.usd[months(h)].mean() / G.usd[months(back(h))].mean() - 1
def obvious(c, h, second):
    x = lambda i: pch(i) - (pch(back(i)) if second else 0); X, Y, i = [], [], back(h)
    while pd.notna(gm(c, back(i))): X.append(x(i)); Y.append(gm(c, i) - gm(c, back(i))); i = back(i)
    X, Y = np.array(X), np.array(Y); return gm(c, back(h)) + (X @ Y) / (X @ X) * x(h) if len(X) >= 6 else nan
F = ['form', 'A_fast', 'B_nomix', 'C_yearago']; S = ['S_last', 'S_yearago', 'S_trend', 'O1', 'O2']; SPAN = {'lf': ('2011-03', '2026-09'), 'css': ('2010-12', '2026-06')}; ALL = {}
def run(c):
    h, e = SPAN[c]; rows = []
    while h <= e:
        m1 = (pd.Period(h, 'M') + 1).start_time; day = U.printed[h] if c == 'lf' and h in U.index else m1 + pd.Timedelta(days=9 if c == 'lf' else 7)
        assert rel(c, back(h)) <= day, h; f, d = formula(c, h, day); n = N[(N.company == c) & (N.half == h) & (N.printed <= day)].sort_values('printed')
        rows.append(dict(company=c, half=h, forecast=day.date(), results=rel(c, h).date(), lead=(rel(c, h) - day).days, actual=gm(c, h), form=f, A_fast=formula(c, h, day, D=45)[0], B_nomix=formula(c, h, day, mix=False)[0], C_yearago=formula(c, h, day, b=back(h, 2))[0],
            S_last=gm(c, back(h)), S_yearago=gm(c, back(h, 2)), S_trend=2 * gm(c, back(h)) - gm(c, back(h, 2)), O1=obvious(c, h, 0), O2=obvious(c, h, 1), company_no=n.margin.iloc[-1] if len(n) else nan, **d)); h = back(h, -1)
    return pd.DataFrame(rows)
def rec(P, f, s, k): a, b = (P[f] - P.actual).abs(), (P[s] - P.actual).abs(); k = k & a.notna() & b.notna(); return int(((a < b) & (P.lead > 0) & k).sum()), int(k.sum()), a[k].mean(), b[k].mean()
def verdict(P, s, out, l8, txt):
    w, n, a, b = rec(P, 'form', s, out); w8 = rec(P, 'form', s, l8)[0]
    r = 'too few' if n < 12 else 'worth building' if w / n >= .7 and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w / n >= .5 else 'skip'
    print(f'BAR {txt} against {s}: {w}/{n} = {w / n:.0%}, miss {a:.2f} v {b:.2f}, last 8 counted {w8}/8 -> {r}')
for c in ('lf', 'css'):
    P = run(c); assert P[['form'] + S].notna().all().all(), P[['half', 'form'] + S]; y = P.half.str[:4].astype(int); out = ~y.between(2020, 2023); l8 = P.index.isin(P.index[out][-8:])
    hm = {s: round((P[s] - P.actual).abs()[out].mean(), 2) for s in S}; HARD = min(hm, key=hm.get); H1 = min(S[:4], key=hm.get); P['HARD'] = P.company_no.fillna(P[HARD])
    print(f'\n######## {c}: {len(P)} halves, {out.sum()} counted. Average miss in points of the simple forecasts on the counted halves: {hm}; hardest {HARD}; without O2 {H1}; company numbers used in {P.company_no.notna().sum()} halves\n')
    seen = P.half.isin(['2025-09', '2026-09']) if c == 'lf' else P.half.isin([]); deal = P.half.isin(['2024-03', '2024-09']) if c == 'lf' else P.half.isin([])
    V = {'counted (outside 2020-23)': out, 'last 8 counted': l8, 'last 8 of the calendar': P.index >= len(P) - 8, 'before 2020': y < 2020, '2024 on': y > 2023, '2020 to 2023': ~out, 'all': out | ~out, 'counted, without seen': out & ~seen, 'counted, without 3D-Gold halves': out & ~deal, 'counted, gold days printed': out & P.D.notna() & P.half.map(lambda h: pd.notna(stand(c, back(h), 'gold_days')))}
    for s in dict.fromkeys(['HARD', H1] + S):
        print(f'== against {s}\n{"":32}' + ''.join(f'{f:>22}' for f in F))
        for n, k in V.items():
            if k.sum(): print(f'{n:32}' + ''.join('{:>5}/{:<3}{:5.2f} v {:5.2f}'.format(*rec(P, f, s, k)) for f in F))
    verdict(P, 'HARD', out, l8, c); verdict(P, H1, out, l8, c + ' without O2')
    up = lambda f: np.sign(P[f] - P.S_last) == np.sign(P.actual - P.S_last); print('right direction against last half, counted:', {f: f'{(up(f) & out).sum()}/{out.sum()}' for f in F + ['O1', 'O2']})
    print('lead days: shortest', P.lead.min(), 'middle', P.lead.median(), 'longest', P.lead.max()); print('usual move from half to half, counted (points):', round((P.actual - P.S_last).abs()[out].mean(), 2), '; average signed error of the formula:', round((P.form - P.actual)[out].mean(), 2))
    lo = [(rec(P, 'form', 'HARD', out & (P.index != i)), P.half[i]) for i in P.index[out]]; q = lambda x: round(x[0][2] / x[0][3], 2); print('leaving out one half: ratio of misses from', min((q(x), x[1]) for x in lo), 'to', max((q(x), x[1]) for x in lo), '; fewest wins', min(x[0][0] for x in lo), 'of', out.sum() - 1)
    P['counted'] = np.where(out, 'yes', ''); P['won'] = np.where(((P.form - P.actual).abs() < (P.HARD - P.actual).abs()), 'yes', ''); print(P.drop(columns='company').round(3).to_string(index=False)); ALL[c] = P
P = pd.concat(ALL.values(), ignore_index=True); out = P.counted == 'yes'; a, b = (P.form - P.actual).abs(), (P.HARD - P.actual).abs(); print(f'\nTogether (one shared gold price, not double evidence): {(a < b)[out].sum()}/{out.sum()}, miss {a[out].mean():.2f} v {b[out].mean():.2f}'); P.to_csv(H / 'periods.csv', index=False, float_format='%.5g')
