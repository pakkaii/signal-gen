"""After the first score: fragility, noise, restatements, bias, and papers published between each notice and its report. Changes nothing in the score."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; P = pd.read_csv(H / 'out_svc/periods.csv'); O = P[P.out].copy(); m = lambda d, c: (d[c] / d.actual - 1).abs() * 100
def line(n, d, f='form'): print(f'{n:44}' + ' '.join(f"| {s[2:]:7} {int((m(d, f) < m(d, s)).sum()):2}/{len(d)} {m(d, f).mean():5.2f} v {m(d, s).mean():5.2f}" for s in ['S_last', 'S_growth']))
print('wins and misses against the two hard rivals'); line('19 quarters outside 2020-23', O); line('last 8', P.tail(8)); line('all 34', P); line('before 2020', O[O.quarter < '2020']); line('2024 on', O[O.quarter > '2024'])
line('without 2018Q4 and 2019Q1', O[~O.quarter.isin(['2018Q4', '2019Q1'])]); line('without 2025Q1', O[O.quarter != '2025Q1'])
for f in ['F_onerate', 'F_plain', 'F_yago']: line('side form ' + f, O, f); line('   last 8', P.tail(8), f)
b = np.minimum(m(O, 'S_last'), m(O, 'S_growth')); print('beats the better of the two each time:', int((m(O, 'form') < b).sum()), 'of', len(O))
e = (O.form / O.actual - 1) * 100; print('forecast too high in', int((e > 0).sum()), 'of', len(O), '; average signed miss', round(e.mean(), 2), '; median miss', round(e.abs().median(), 2), '; largest', round(e.abs().max(), 1))
l = O.S_last; d = np.sign(O.form - l) == np.sign(O.actual - l); print('right direction against last quarter:', int(d.sum()), 'of', len(O)); e8 = (P.form / P.actual - 1).tail(8) * 100; print('last 8 signed misses:', e8.round(1).tolist())
rng = np.random.default_rng(1)
for s in (1, 2, 3):
    w = [[(m(O.assign(form=O.form * (1 + rng.normal(0, s / 100, len(O)))), 'form') < m(O, r)).sum() for r in ('S_last', 'S_growth')] for _ in range(2000)]; print(f'random noise of {s}% on the forecast: average wins against last / growth', np.mean(w, axis=0).round(1), 'of 19')
A = pd.read_csv(H / 'data/all_columns.csv'); A['svc'] = A.fin + A.prop_all; f = A[A.report == A.q].set_index('q').svc; A['chg'] = (A.svc / A.q.map(f) - 1) * 100; print('\nlater restatements of services revenue above 0.5%:'); print(A[(A.report > A.q) & (A.chg.abs() > .5)][['report', 'q', 'svc', 'chg']].drop_duplicates('q').round(2).to_string(index=False))
D = pd.read_csv(H / 'documents.csv'); N = pd.read_csv(H / 'dates.csv').pivot(index='quarter', columns='kind', values='date'); skip = 'Barom|Tranzakciósz|Részvények száma|Saját részv|végi részv|Alapszab|Mérősz|mérősz'
print('\npapers between notice and report, routine ones left out:')
for q in P.quarter:
    k = D[(D.date > N.measures[q]) & (D.date < N.report[q]) & ~D.name.str.contains(skip)]; print(q, N.measures[q], N.report[q], '|', '; '.join(k.name.str.strip().str[:60]))
