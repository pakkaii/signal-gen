"""Weichai Power: forecasts of the logistics segment (figure A) and of group revenue (figure B), and the score. Rules: frozen_choices.json.
Written before any segment or group figure was put in a table. Needs kion.csv, segment.csv, group.csv, guidance.csv and the ECB file in data/.   score.py > out_first.txt
Money in RMB million unless said. A half is written 2015.0 (January to June) or 2015.5 (July to December). Leads in calendar days."""
import io, pathlib, zipfile
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; nan = np.nan
K = pd.read_csv(H / 'kion.csv', parse_dates=['release']).set_index('quarter'); SG = pd.read_csv(H / 'segment.csv', parse_dates=['release']).set_index('period')
GR = pd.read_csv(H / 'group.csv', parse_dates=['release']).set_index('period'); GD = pd.read_csv(H / 'guidance.csv', parse_dates=['date'])
X = pd.read_csv(io.BytesIO(zipfile.ZipFile(next(H.glob('data/eurofxref-hist*.zip'))).open('eurofxref-hist.csv').read()), parse_dates=['Date']).set_index('Date').sort_index()
CNY = X.CNY.dropna(); USD = X.USD.dropna()
DEM_USD, DEM_FROM = 1796., pd.Period('2016-11', 'M')                                        # Dematic: sales of 2015 as printed on KION's slides of 21 June 2016 (US$ million); in KION's accounts from 1 November 2016
yr = lambda h: int(h); two = lambda h: h % 1 > 0; name = lambda h: f'{yr(h)}H{2 if two(h) else 1}'
def months(h): return pd.period_range(f'{yr(h)}-{7 if two(h) else 1:02d}', periods=6, freq='M')
def mean(s, ms): return float(s[s.index.to_period('M').isin(ms)].mean())
FX = lambda h: mean(CNY, months(h)); FXY = lambda y: mean(CNY, pd.period_range(f'{y}-01', periods=12, freq='M'))
FXQ = lambda q: mean(CNY, pd.period_range(pd.Period(q, 'Q').asfreq('M', 's'), periods=3, freq='M'))
qs = lambda h: [f'{yr(h)}Q{i}' for i in ((3, 4) if two(h) else (1, 2))]
KH = lambda h: float(K.revenue[qs(h)].sum())                                               # KION revenue in the half, EUR million, first printed
def ytd(h):                                                                                # KION's revenue in yuan as the parent's paper adds it up: a full year at the year's average rate, less the first half at the half's
    return (KH(h - .5) + KH(h)) * FXY(yr(h)) if two(h) else KH(h) * FX(h)
SEGY = lambda h: float(SG.value[f'FY{yr(h)}' if two(h) else f'{yr(h)}H1'])                 # as printed: six months, or the full year
def seg(h): return SEGY(h) - (SEGY(h - .5) if two(h) and h > 2014.5 else 0)                # KION entered at the end of June 2014, so the year 2014 is the second half
def rel(h): return SG.release[f'FY{yr(h)}' if two(h) else f'{yr(h)}H1']
def ratio(h):                                                                              # parent's segment over KION's revenue in yuan, both as added up in the parent's newest paper, which covers half h
    return SEGY(h) / (KH(2014.5) * FX(2014.5) if h == 2014.5 else ytd(h))
def inside(h): return sum(m >= DEM_FROM for m in months(h))                                # months of the half with Dematic inside KION
def dem(k, h, cur=CNY): return DEM_USD / 12 * (inside(h) - inside(k)) * mean(cur, months(h)) / mean(USD, months(h))   # Dematic sales missing from half k when it stands for half h
def P(k, h):                                                                               # segment in half k on half h's footing, for the simple forecasts only
    s = KH(k) * FX(k) * ratio(2014.5) if k == 2014. else seg(k)                            # first half of 2014: KION was not yet inside, so its own sales stand in
    return s + dem(k, h)
ONE = pd.Series(1., USD.index)
def kq(h):                                                                                 # KION's growth in the quarter it reports early (first or third), like for like for Dematic
    q = f'{yr(h)}Q{3 if two(h) else 1}'; p = f'{yr(h) - 1}Q{q[-1]}'; b = K.prior[q] if K.prior[q] == K.prior[q] else K.revenue[p]
    ms = pd.period_range(pd.Period(q, 'Q').asfreq('M', 's'), periods=3, freq='M'); add = DEM_USD / 12 * (sum(m >= DEM_FROM for m in ms) - sum(m - 12 >= DEM_FROM for m in ms)) / mean(USD, ms)
    return K.revenue[q] / (b + add)
def share1(y): a, b = KH(y) + dem(y, y + 1., ONE), KH(y + .5) + dem(y + .5, y + 1., ONE); return a / (a + b)      # last year's first-half share of KION's sales, like for like
def guid(kind, h):                                                                         # newest printed number for the year on the forecast date (before KION's own result for the half)
    g = GD[(GD.kind == kind) & (GD.year == yr(h)) & (GD.date < fdate(h))].sort_values('date'); return g.iloc[-1] if len(g) else None
fdate = lambda h: K.release[qs(h)[1]]
def S_guid(h):
    g = guid('kion', h)
    if g is not None:
        m = (g.low + g.high) / 2
        if g.excludes_dematic == 1: m += DEM_USD / 12 * 2 / mean(USD, months(2016.5)) if two(h) else 0
        return ((m - KH(h - .5)) if two(h) else m * share1(yr(h) - 1)) * FX(h) * ratio(h - .5)
    g = guid('weichai_kion', h)
    if g is None: return nan
    m = (g.low + g.high) / 2; return m - seg(h - .5) if two(h) else m * share1(yr(h) - 1)
def rowA(h):
    a, y, z = h - .5, h - 1, h - 1.5; assert rel(a) <= fdate(h) and K.release[qs(h)[1]] < rel(h), h
    g = P(a, h) / P(z, h) if z >= 2014 else 1.
    if h == 2015.: g = 1.                                                                  # no earlier growth of the segment exists
    return dict(half=name(h), forecast=fdate(h).date(), results=rel(h).date(), lead=(rel(h) - fdate(h)).days, actual=seg(h), ratio_used=ratio(a), ratio_true=ratio(h),
        form=ratio(a) * ytd(h) - (SEGY(a) if two(h) else 0), F_half=KH(h) * FX(h) * seg(a) / (KH(a) * FX(a)), F_yearago=KH(h) * FX(h) * (seg(y) / (KH(y) * FX(y)) if y > 2014 else ratio(2014.5)), F_plain=ytd(h) - (ytd(a) if two(h) else 0),
        S_last=P(a, h), S_yearago=P(y, h), S_growth=P(y, h) * g, S_fx=P(y, h) * FX(h) / FX(y), S_kq=P(y, h) * kq(h), S_kqfx=P(y, h) * kq(h) * FX(h) / FX(y), S_guid=S_guid(h))
def rowB(h, A):
    y, t = h - 1, two(h); q, qy = f'{yr(h)}Q{3 if t else 1}', f'{yr(h) - 1}Q{3 if t else 1}'; G = lambda k: float(GR.value[f'FY{yr(k)}'] - GR.value[f'{yr(k)}H1']) if two(k) else float(GR.value[f'{yr(k)}H1'])
    if q not in GR.index or f'{yr(y)}H1' not in GR.index or y < 2014.5: return None
    if GR.release[q] > fdate(h): return None
    r = A['ratio_used']; k1 = K.revenue[q] * FXQ(q) * r; kpq = K.prior[q] if K.prior[q] == K.prior[q] else K.revenue[qy]; k1y = kpq * FXQ(qy) * r
    rest = float(GR.value[q]) - k1; resty = float(GR.prior[q]) - k1y; gy = G(y); g1y = float(GR.value[qy]) if qy in GR.index else float(GR.prior[q])
    grow = float(GR.value[q] / GR.prior[q]); pl = G(h - .5) if h - .5 >= 2014.5 else nan; pz = G(h - 1.5) if h - 1.5 >= 2014.5 else nan
    b = guid('weichai_group', h); bud = nan
    if b is not None: m = (b.low + b.high) / 2; bud = m - G(h - .5) if t else m * G(y) / (G(y) + G(y + .5))
    rel_ = GR.release[f'FY{yr(h)}' if t else f'{yr(h)}H1']
    return dict(half=name(h), forecast=fdate(h).date(), results=rel_.date(), lead=(rel_ - fdate(h)).days, actual=G(h),
        B_form=A['form'] + (gy - seg(y)) * rest / resty, B_last=pl, B_yearago=gy, B_growth=gy * pl / pz if pz == pz else gy, B_double=2 * float(GR.value[q]), B_extend=gy * grow, B_quarterplus=float(GR.value[q]) + (gy - g1y), B_budget=bud)
HALVES = [2015 + i / 2 for i in range(23)]                                                 # January-June 2015 to January-June 2026
def table(P_, F, S, title):
    Y = P_.half.str[:4].astype(int); out = ~Y.between(2020, 2023); n = len(P_); last8 = pd.Series(np.arange(n) >= n - 8); M = pd.DataFrame({c: (P_[c] / P_.actual - 1).abs() * 100 for c in F + S})
    full = [s for s in S if M[s][out].notna().all()]; hm = {s: round(float(M[s][out].mean()), 2) for s in full}; HARD = min(hm, key=hm.get)
    print(f'\n######## {title}\n{n} halves, {out.sum()} outside 2020-23. Average miss of the simple forecasts outside 2020-23: {hm}; hardest: {HARD}')
    for s in S:
        if s not in full: k = out & M[s].notna(); print(f'  {s}: only {k.sum()} counted halves; ' + (f'miss {M[s][k].mean():.2f}, main form there {M[F[0]][k].mean():.2f}, won {(M[F[0]] < M[s])[k].sum()}' if k.sum() else 'none'))
    bought = P_.half.isin(['2016H2', '2017H1', '2017H2'])
    views = {'outside 2020-23': out, 'last 8': last8, '2015 to 2019': Y < 2020, '2024 on': Y > 2023, 'last 8 outside 2020-23': out & (out[::-1].cumsum()[::-1] <= 8), '2020-23': ~out, 'all': out | ~out, 'outside, no Dematic halves': out & ~bought, 'outside, not part-seen': out & ~P_.half.isin(['2025H1', '2026H1']),
             'first halves, outside': out & P_.half.str.endswith('1'), 'second halves, outside': out & P_.half.str.endswith('2')}
    def rec(f, s, k, d=1.): e = (P_[f] * d / P_.actual - 1).abs() * 100; k = k & e.notna() & M[s].notna(); return int(((e < M[s]) & (P_.lead > 0) & k).sum()), int(k.sum()), e[k].mean(), M[s][k].mean()
    for s in [HARD] + [x for x in S if x != HARD]:
        print(f'== against {s}\n{"":28}' + ''.join(f'{f:>24}' for f in F))
        for v, k in views.items(): print(f'{v:28}' + ''.join('{:>6}/{:<3}{:6.2f} v {:5.2f}'.format(*rec(f, s, k)) for f in F))
    w, m, a, b = rec(F[0], HARD, out); L8 = 'last 8' if M[HARD][last8].notna().all() else 'last 8 outside 2020-23'; w8, m8, a8, b8 = rec(F[0], HARD, views[L8])    # guidance gives no number in 2020 to 2023
    print(f'BAR: {w}/{m} = {w / m:.0%}, miss {a:.2f} v {b:.2f}; {L8} {w8}/{m8}, {a8:.2f} v {b8:.2f} ->', 'too few halves' if m < 12 else 'worth building' if w / m >= .7 and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w / m >= .5 else 'skip')
    best = M[S].min(axis=1); print(f'against whichever simple forecast came closest each time (hindsight, for information): won {int((M[F[0]] < best)[out].sum())}/{out.sum()}')
    print('lead days: shortest', P_.lead.min(), 'median', P_.lead.median(), 'longest', P_.lead.max())
    print('forecast shifted by', {f'{d:+.1f}%': tuple(round(float(x), 2) for x in rec(F[0], HARD, out, 1 + d / 100)) for d in (-3, -2, -1, -.5, .5, 1, 2, 3)})
    lo = [(rec(F[0], HARD, out & (P_.index != i)), P_.half[i]) for i in P_.index[out]]; print('dropping one half: ratio of misses from', min((round(float(x[0][2] / x[0][3]), 3), x[1], x[0][:2]) for x in lo), 'to', max((round(float(x[0][2] / x[0][3]), 3), x[1], x[0][:2]) for x in lo))
    big = (P_[HARD] / P_.actual - 1).abs()[out]; top = big[big >= big.quantile(2 / 3)].index; print(f'halves where the hardest simple forecast was furthest off (top third): won {int((M[F[0]] < M[HARD])[top].sum())}/{len(top)}; the rest {int((M[F[0]] < M[HARD])[out[out].index.difference(top)].sum())}/{out.sum() - len(top)}')
    t = P_[['half', 'forecast', 'results', 'lead', 'actual', F[0], HARD]].copy()
    for c in (F[0], HARD): t[c + ' %'] = (P_[c] / P_.actual - 1) * 100
    t['won'] = np.where((M[F[0]] < M[HARD]) & (P_.lead > 0), 'yes', ''); print('\n' + t.round(2).to_string(index=False)); return M
A = [rowA(h) for h in HALVES]; PA = pd.DataFrame(A); print('Ratio of the parent\'s segment to KION\'s sales in yuan, by paper: ' + ', '.join(f'{name(h) if not two(h) else "FY" + str(yr(h))} {ratio(h):.4f}' for h in [2014.5] + HALVES))
table(PA, ['form', 'F_half', 'F_yearago', 'F_plain'], ['S_last', 'S_yearago', 'S_growth', 'S_fx', 'S_kq', 'S_kqfx', 'S_guid'], 'FIGURE A: logistics segment, sales to outside customers'); PA.to_csv(H / 'periods_a.csv', index=False, float_format='%.6g')
B = [b for b in (rowB(h, a) for h, a in zip(HALVES, A)) if b]; PB = pd.DataFrame(B)
table(PB, ['B_form'], ['B_last', 'B_yearago', 'B_growth', 'B_double', 'B_extend', 'B_quarterplus', 'B_budget'], 'FIGURE B (for information): group revenue'); PB.to_csv(H / 'periods_b.csv', index=False, float_format='%.6g')
