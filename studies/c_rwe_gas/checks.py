"""Later checks, named in frozen_choices.json before the score. None decides the verdict."""
import numpy as np, pandas as pd, score as S
SEEN = ['2017H1', '2017H2', '2018H1', '2018H2', '2024Q1', '2024Q2', '2024Q3', '2025Q1', '2025Q2', '2025Q3', '2026Q1']
def show(t, x, names=S.NAMES_A):
    for k in (1, 2):
        if len(x): print(f'{t:44} measure {k}', S.verdict(x, names, k)[0])
d = S.build(); c = d[d.counted]
show('counted (as scored)', c); show('metered alone: quarters', c[c.quarterly]); show('metered alone: quarters and 2019H2', c[c.quarterly | (c.period == '2019H2')])
show('not seen before', c[~c.period.isin(SEEN)]); show('seen before', c[c.period.isin(SEEN)])
show('quarters 1 and 4', c[c.quarterly & c.part.isin([1, 4])]); show('quarters 2 and 3', c[c.quarterly & c.part.isin([2, 3])])
show('2020 to 2023', d[d.scored & d.year.between(2020, 2023)])
for p in ['Pembroke', 'Staythorpe', 'Didcot B', 'Little Barford', 'Great Yarmouth', "King's Lynn"]:
    x = S.build(drop=p); show('without ' + p, x[x.counted])
x = S.build(col='metered_net_gwh'); show('negative half-hours kept', x[x.counted])
r, m, w = S.verdict(c, S.NAMES_A, 1); print('one win flipped:', r['wins'] - 1, 'of', r['n'], 'needed', np.ceil(.7 * r['n']))
for i in c.index:
    q = S.verdict(c.drop(i), S.NAMES_A, 1)[0]
    if q['verdict'] != r['verdict']: print('without', c.period[i], q)
# planned months scaled up to full hours
old = pd.read_csv
def filled(f, *a, **k):
    t = old(f, *a, **k)
    if str(f).endswith('monthly_units.csv'):
        full = t.month.map(lambda z: pd.Period(z, 'M').days_in_month * 24); t['planned_gwh'] *= full / t.planned_hours; t['planned_hours'] = full.where(t.planned_hours.notna())
    return t
pd.read_csv = filled; x = S.build(); pd.read_csv = old
show('missing planned days filled up', x[x.counted]); show('missing planned days filled: half-years', x[x.counted & ~x.quarterly])
print(x[~x.quarterly][['period', 'actual', 'count', 'ratio', 'main', 'ya', 'nat_ya', 'nat_avg4']].round(3).to_string(index=False))
print('fallbacks to the year-ago figure:', dict(zip(c.period, c.fallbacks)))
