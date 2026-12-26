"""Recheck of COSCO SHIPPING Holdings. List: lists/cosco.md. Offline; the study's own files, read only.   cosco.py > out_cosco.txt
Prints no figure of OOCL's (that table is private)."""
import csv, io, pathlib, re, zipfile
import numpy as np, pandas as pd
from grade_cmb import Score
H = pathlib.Path(__file__).resolve().parent; C = H.parent / 'c_cosco'; Q = pd.Period; nan = np.nan
SH = pd.read_csv(C / 'shares.csv', parse_dates=['public']).sort_values('public')
N = pd.read_csv(C / 'ooil_quarters.csv', parse_dates=['date']); N.index = pd.PeriodIndex(N.quarter, freq='Q')
X = pd.read_csv(io.BytesIO(zipfile.ZipFile(next(C.glob('data/eurofxref-hist*.zip'))).open('eurofxref-hist.csv').read()), parse_dates=['Date']).set_index('Date').sort_index()
FX = (X.CNY / X.USD).dropna(); FX = FX.groupby(FX.index.to_period('Q')).mean(); O = N.rev / 1e3 * FX.reindex(N.index)
BULK, JOIN = Q('2016Q2'), Q('2018Q3'); SKIP = ('2016Q1', '2016Q2', '2018Q3'); days = lambda q: (q.end_time.normalize() - q.start_time).days + 1
# China freight index: averages quoted in COSCO's own papers, as typed and checked against the papers in c_cosco/review.py
c15, h15, n15, y15 = 739 / .698, 970, 694 / .756, 872; h17 = 796.58 + 31.37; I1 = 2 * 796.58 / 1.954
IX = {'2015Q1': c15, '2015Q2': 2 * h15 - c15, '2015Q3': 3 * n15 - 2 * h15, '2015Q4': 4 * y15 - 3 * n15, '2016Q1': 739, '2016Q2': 2 * 690.9 - 739, '2016Q3': 3 * 694 - 2 * 690.9, '2016Q4': 4 * 710.71 - 3 * 694, '2017Q1': 825.3, '2017Q2': 2 * h17 - 825.3, '2018Q1': I1, '2018Q2': I1 * .954}
IY = {'2025Q3': 1 - .3949, '2026Q1': 1 - .1632}

def run(f):
    R = pd.read_csv(C / f, parse_dates=['release_date']); R.index = pd.PeriodIndex(R.period, freq='Q'); out = {}
    for q in pd.period_range('2015Q1', '2026Q3', freq='Q'):
        if str(q) in SKIP: continue
        fd = N.date[q]; y = float(R.value[q])
        def v(k):
            if k not in R.index or R.release_date[k] > fd or (q > BULK and k < BULK): return nan
            return float(R.value[k]) + (float(O[k]) if k < JOIN <= q else 0)
        s = SH[SH.public <= fd]; a = float(s.container.iloc[-1] / s.total.iloc[-1]); r1, r2, r4, r5, r8 = (v(q - i) for i in (1, 2, 4, 5, 8)); on = lambda g: r1 * (a * g + 1 - a)
        g = O[q] / O[q - 1]; gd = N.rev[q] / N.rev[q - 1]; gt = N.teu[q] / N.teu[q - 1]; x = FX[q] / FX[q - 1]; x4 = FX[q] / FX[q - 4]; d = days(q) / days(q - 1); four = [v(q - i) for i in (1, 2, 3, 4)]
        ch = [v(q - 4 * j) / v(q - 4 * j - 1) for j in (1, 2, 3)]; ch = [c for c in ch if c == c]; season = float(np.mean(ch)) if ch else 1.
        yb = r4 if r4 == r4 else r1; has = r4 == r4 and r5 == r5; gb = r4 * r1 / r5 if has else r1
        ix = IX[str(q)] / IX[str(q - 1)] if str(q) in IX and str(q - 1) in IX else nan
        out[str(q)] = dict(actual=y, lead=(R.release_date[q] - fd).days,
            MAIN=on(g), **{'no share: all moves with OOCL': r1 * g, 'no currency step': on(gd), 'no share, no currency step': r1 * gd, "OOCL's price per box only": on(g / gt), "OOCL's box count only": on(gt),
                "only OOCL's own part moves": r1 + O[q] - O[q - 1] if q > JOIN else nan,
                'swap: year ago x OOCL yearly growth x drift': r4 * O[q] / (N.rev_yearago[q] / 1e3 * FX[q - 4]) * (r1 / O[q - 1]) / (r5 / O[q - 5]) if r5 == r5 and q - 5 in O.index else nan,
                'last quarter': r1, 'last quarter x rate on the share': on(x), 'last quarter x rate': r1 * x, 'last quarter x days': r1 * d, 'last quarter x days x rate on the share': on(x) * d, 'last quarter x usual season': r1 * season, 'last quarter x usual season x rate on the share': on(x) * season,
                'last quarter x freight index on the share': on(ix), 'last quarter x freight index x rate, on the share': on(ix * x), 'freight index, best build (10 quarters)': on(ix) if ix == ix else yb * IY.get(str(q), nan),
                'year ago': yb, 'year ago x rate': r4 * x4 if r4 == r4 else r1 * x, 'year ago x latest growth': gb, 'year ago x latest growth x rate': gb * (x4 / (FX[q - 1] / FX[q - 5]) if has else x),
                'average of two years': (r4 + r8) / 2, 'average of two years x rate': (r4 * x4 + r8 * FX[q] / FX[q - 8]) / 2, 'average of last four quarters': float(np.mean(four)), 'average of last four quarters x rate': float(np.mean([z * FX[q] / FX[q - i] for i, z in enumerate(four, 1)])),
                'last quarter x its own latest growth': r1 * r1 / r2, 'last quarter x its own latest growth x rate': r1 * r1 / r2 * x / (FX[q - 1] / FX[q - 2])})
    return pd.DataFrame(out).T
SHORT = ['no share: all moves with OOCL', 'no currency step', 'no share, no currency step', "OOCL's price per box only", "OOCL's box count only", "only OOCL's own part moves"]
def show(f, title, want):
    P = run(f); P = P[~P.index.str[:4].astype(int).isin(range(2020, 2024))]; cols = [c for c in P if c not in ('actual', 'lead')]; E = pd.DataFrame({c: (P[c] / P.actual - 1).abs() * 100 for c in cols}); S = Score(E, '%', P.lead > 0)
    print('=' * 110); print(title); x = S.rec('MAIN', 'last quarter'); got = (x['w'], x['n'], x['w8'], round(x['a'], 2), round(x['b'], 2)); print('recorded', want, ' rebuilt', got, ' same:', got == want); assert got == want
    assert (P.index[-8:] >= '2024Q4').all() and len(P) == 28
    S.report('MAIN', SHORT, [c for c in cols if c not in SHORT + ['MAIN'] and not c.startswith('swap')], [c for c in cols if c.startswith('swap')])
    print('\nSame-evening quarters, counted as lost:', list(P.index[P.lead <= 0])); b = S.hardest(SHORT); i = E.index
    print('main formula and best shorter form apart by, on average:', f"{((P.MAIN / P[b] - 1).abs() * 100).mean():.2f}% of revenue; largest {((P.MAIN / P[b] - 1).abs() * 100).max():.2f}%; since 2019 at most {((P.MAIN / P[b] - 1).abs() * 100)[i >= '2019'].max():.2f}%")
    return S
SS = show('revenue_amended.csv', 'WITH THE CORRECTED 2014 BASE FIGURES (the write-up\'s tables)', (21, 28, 6, 2.90, 9.66))
print('\n\n'); show('revenue.csv', 'FIRST RUN, WITHOUT THAT CORRECTION', (21, 28, 6, 3.50, 10.27))
print('\n\nADDED AFTER THE SCORES (corrected base figures, against last quarter x days)'); r = 'last quarter x days'; i = SS.E.index; L = SS.lead
for n, k in {'quarters with a lead only': i[L], 'without the half-seen 2026Q3': i.drop('2026Q3'), 'OOIL inside the group (from 2018Q4)': i[i >= '2018Q4'], 'before OOIL joined': i[i < '2018Q3']}.items(): x = SS.rec('MAIN', r, k); print(f"   {n:38s} won {x['w']} of {x['n']}, last 8 {x['w8']}, {x['a']:.2f} v {x['b']:.2f}  ->  {x['g']}")
print('   how the wins moved from "last quarter": lost now, won before', [p for p in i if L[p] and SS.E['last quarter'][p] > SS.E.MAIN[p] >= SS.E[r][p]], '; won now, lost before', [p for p in i if L[p] and SS.E['last quarter'][p] <= SS.E.MAIN[p] < SS.E[r][p]])
print('   by how much, in points:', {p: round(float(SS.E.MAIN[p] - SS.E[r][p]), 2) for p in i if SS.E.MAIN[p] >= SS.E[r][p]})
