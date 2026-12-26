"""Recheck of Boeing (Commercial Airplanes revenue). List: lists/boeing.md. Offline; the study's own files, read only.   boeing.py > out_boeing.txt"""
import ast, pathlib, re
import numpy as np, pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
from grade_cmb import Score
H = pathlib.Path(__file__).resolve().parent; B = H.parent / 'c_boeing'; M = ['737', '747', '767', '777', '787']
src = (B / 'analyse.py').read_text(encoding='utf-8'); LIST = {k: eval(compile(ast.Expression(v), '', 'eval')) for k, v in zip(M, next(n.value.values for n in ast.parse(src).body if isinstance(n, ast.Assign) and n.targets[0].id == 'LIST'))}
W0 = {m: LIST[m] / LIST['737'] for m in M}
D = pd.read_csv(B / 'deliveries.csv', dtype={'model': str}).pivot_table(index='period_end', columns='model', values='deliveries', aggfunc='sum')[M].astype(float)
R = pd.read_csv(B / 'reported.csv', index_col='period_end'); rev, prior = R.reported_value, R.year_ago_comparative_same_release; idx = list(rev.index)
back = lambda p, k: (pd.Period(p, 'Q') - k).end_time.strftime('%Y-%m-%d'); allrev = pd.concat([pd.Series({back(p, 4): prior[p] for p in idx if back(p, 4) not in rev}), rev]).sort_index(); assert list(allrev.index) == list(D.index)
at = lambda s, k: s.shift(k).reindex(idx); hol = USFederalHolidayCalendar().holidays('2013-01-01', '2026-12-31')
wd = pd.Series({p: len(pd.bdate_range(pd.Period(p, 'Q').start_time, p).difference(hol)) for p in D.index}, dtype=float)
def four(w): return at(allrev.rolling(4).sum() / w.rolling(4).sum(), 1) * w.reindex(idx)
def last(w): return at(allrev / w, 1) * w.reindex(idx)
def year(w): return prior * w.reindex(idx) / at(w, 4)
W, N, T = sum(D[m] * W0[m] for m in M), D.sum(axis=1), D['737'] + 2 * (D.sum(axis=1) - D['737'])
r1, r4 = at(allrev, 1), at(allrev, 4); chg = allrev / allrev.shift(1); usual = pd.concat([at(chg, 4 * j) for j in (1, 2, 3)], axis=1).mean(axis=1).fillna(1); d1, d4 = wd.reindex(idx) / at(wd, 1), wd.reindex(idx) / at(wd, 4); avg = at(allrev.rolling(4).mean(), 1); growth = at(rev / prior, 1)
SHORT = {'no price weights: plain count': four(N), 'no price list: wide-body = 2': four(T), "no average: last quarter's ratio": last(W), "no average: last year's revenue x weighted growth": year(W), 'no weights, no average: count, last ratio': last(N), "no weights, no average: last year's revenue x count growth": year(N)}
NOS = {'last quarter': r1, 'last quarter x working days': r1 * d1, 'year ago x latest growth (= last quarter x season)': prior * growth, 'year ago x latest growth x working days': prior * growth * d4 / (at(wd, 1) / at(wd, 5)), 'last quarter x usual season': r1 * usual,
    'average of last four quarters': avg, 'average of last four quarters x working days': wd.reindex(idx) * at(allrev.rolling(4).sum() / wd.rolling(4).sum(), 1), 'year ago': prior, 'year ago x working days': prior * d4, 'average of same quarter in two years': (prior + at(allrev, 8)) / 2}
INFO = {'swap: drift-adjusted ratio': W.reindex(idx) * at(allrev / W, 4) * at(allrev / W, 1) / at(allrev / W, 5)}
F = pd.DataFrame({'MAIN': four(W), **SHORT, **NOS, **INFO}); old = pd.read_csv(B / 'deep_forecasts.csv', index_col='period_end'); t = [p for p in idx[1:] if not '2020' <= p[:4] <= '2023']; assert len(t) == 31
pairs = {'MAIN': '2 no-fit', "no average: last quarter's ratio": '1 solo', "no average: last year's revenue x weighted growth": '3 no-fit', 'no weights, no average: count, last ratio': '4a', 'no price weights: plain count': '4b', "no weights, no average: last year's revenue x count growth": '4c', 'swap: drift-adjusted ratio': '5 no-fit'}
gap = {a: float((F[a] - old[next(c for c in old if c.startswith(b))]).abs().max()) for a, b in pairs.items()}; assert max(gap.values()) <= .51, gap; print('forecasts rebuilt; largest gap to the saved ones (rounded to $1m):', round(max(gap.values()), 2))
name = lambda p: f'{p[:4]}Q{int(p[5:7]) // 3}'; E = F.loc[t].sub(rev[t], axis=0).abs(); E.index = [name(p) for p in t]; S = Score(E, '$m', dec=0)
x = S.rec('MAIN', 'last quarter'); got = (x['w'], x['n'], x['w8'], round(x['a']), round(x['b'])); want = (26, 31, 7, 572, 1998); print('recorded', want, ' rebuilt', got, ' same:', got == want); assert got == want
S.report('MAIN', list(SHORT), list(NOS), list(INFO))
print('\nWITHOUT THE TWO QUARTERS WHOSE REVENUE BOEING GAVE EARLY (2024Q3, 2024Q4)'); S2 = Score(E.drop(['2024Q3', '2024Q4']), '$m', dec=0); S2.views('MAIN', S2.hardest(list(NOS)), 'Grade A'); S2.views('MAIN', S2.hardest(list(SHORT)), 'Grade B')
fl = {name(p) for p in pd.read_csv(B / 'scope_changes.csv', dtype=str).query("exclude == '1'").period_end}; S3 = Score(E.drop([p for p in E.index if p in fl]), '$m', dec=0)
print('\nWITHOUT THE DISTORTED QUARTERS (the study\'s list: grounding, 787 halts, accident, strike)'); S3.views('MAIN', S3.hardest(list(NOS)), 'Grade A'); S3.views('MAIN', S3.hardest(list(SHORT)), 'Grade B'); print('   average misses of the shorter forms there:', {k: round(S3.E[k].mean()) for k in ['MAIN', *SHORT]})
print('\nADDED AFTER THE SCORES: the year-ago revenue as it stood a year earlier. The study takes it from the same release as the result, so changes made later slip in.')
S4 = Score(E.assign(**{'known: last year x weighted growth': (at(allrev, 4) * W.reindex(idx) / at(W, 4))[t].sub(rev[t]).abs().values, 'known: last year x count growth': (at(allrev, 4) * N.reindex(idx) / at(N, 4))[t].sub(rev[t]).abs().values}), '$m', dec=0)
print('  ', S4.line('MAIN', 'known: last year x weighted growth')); print('  ', S4.line('MAIN', 'known: last year x count growth')); print('   year-ago figures changed by more than $1m in:', [name(p) for p in t if abs(at(allrev, 4)[p] - prior[p]) > 1])
k = 'no price list: wide-body = 2'; S4.views('MAIN', k, 'Grade B if that form is set aside'); S4.fragile('MAIN', k, 'that grade B'); S4.fragile(k, 'last quarter x usual season', 'wide-body = 2 against the hardest without deliveries')
