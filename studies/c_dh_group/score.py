"""DH Group: services revenue from its own quarterly measures notice. Rules: frozen_choices.json. Written before any figure was read.
Run: score.py [svc|total|fin]; svc is the verdict, the others are for information."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
what = sys.argv[1] if len(sys.argv) > 1 else 'svc'; OUT = H / f'out_{what}'; OUT.mkdir(exist_ok=True); nan = np.nan
def table(name, dates): d = pd.read_csv(H / name, parse_dates=dates); d.index = pd.PeriodIndex(d.quarter, freq='Q'); assert d.index.is_unique; return d
# revenue.csv: quarter, public (date the figure was first printed), fin, prop, total, italy (0 before 2022), HUF m
R = table('revenue.csv', ['public']); R['svc'] = R.fin + R.prop; assert R[['public', 'fin', 'prop', 'total', 'italy']].notna().all().all()
# notices.csv: quarter, date, and for t (this quarter), l (the one before), y (a year before), all from that quarter's notice: hu_, pl_, it_ loans; net_ commission of consolidated countries printed for t and l
N = table('notices.csv', ['date']); N['tot_t'] = N.hu_t + N.pl_t + N.it_t; N['tot_l'] = N.hu_l + N.pl_l + N.it_l; N['tot_y'] = N.hu_y + N.pl_y + N.it_y
rows = []
for p in pd.period_range('2018Q1', '2026Q3', freq='Q'):
    n, l, y, z = N.loc[p], p - 1, p - 4, p - 5; fd = n.date
    r = lambda k, c: float(R[c][k]) if k in R.index and R.public[k] <= fd else nan
    assert R.public[p] > fd and R.public[l] <= fd, p
    it = r(l, 'italy') * n.it_t / n.it_l if p >= pd.Period('2022Q2') else (nan if p == pd.Period('2022Q1') else 0.0)
    loans = it + (r(l, 'fin') - r(l, 'italy')) * (n.hu_t + n.pl_t) / (n.hu_l + n.pl_l); gt, gn = n.tot_t / n.tot_l, n.net_t / n.net_l
    prop = {'svc': r(l, 'prop') * gn, 'fin': 0.0, 'total': r(l, 'prop') * gn + r(l, 'total') - r(l, 'svc')}[what]
    v = lambda k: r(k, what)
    rows.append(dict(quarter=str(p), results_date=R.public[p], forecast_date=fd, actual=float(R[what][p]), form=loans + prop, F_onerate=r(l, 'fin') * gt + prop, F_plain=v(l) * gt,
                     F_yago=v(y) * n.tot_t / n.tot_y * (v(l) / v(z)) / (N.tot_t[l] / N.tot_y[l]), **T.simple(v, p), S_guid=nan))
P = pd.DataFrame(rows); print('figure:', what, '; not scored:', list(P[P.form.isna()].quarter)); assert P[T.S + ['actual', 'F_onerate', 'F_plain', 'F_yago']].notna().all().all()
extra = {'before 2020': lambda d: d.quarter < '2020', '2024 on': lambda d: d.quarter >= '2024', 'outside, no 2018Q4-2019Q1': lambda d: d.out & ~d.quarter.isin(['2018Q4', '2019Q1']),
         'outside, no 2025Q1': lambda d: d.out & (d.quarter != '2025Q1'), 'outside, no 2026Q3': lambda d: d.out & (d.quarter != '2026Q3')}
T.report(P, ['F_onerate', 'F_plain', 'F_yago'], [], extra, OUT)
o = P[~P.quarter.str[:4].astype(int).between(2020, 2023)]; m = lambda s: (o[s] / o.actual - 1).abs() * 100
print('\nmiss on the scored quarters outside 2020-23:', {s: round(float(m(s).mean()), 2) for s in ['form', 'F_onerate', 'F_plain', 'F_yago'] + T.S})
print('form wins there against each:', {s: int((m('form') < m(s)).sum()) for s in ['F_onerate', 'F_plain', 'F_yago'] + T.S}, 'of', len(o))
