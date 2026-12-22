"""Embraer Executive Aviation revenue from its own business-jet deliveries: frozen_choices.json + frozen_amendment.json. Run once; output kept in score_first_run.txt."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import numpy as np, pandas as pd
from trio_score import report, simple, load, getter
X = H / "extraction"; Q = lambda s: pd.Period(s, "Q"); D = lambda n: pd.Timedelta(days=n)
R = load(X / 'exec_reported.csv'); R.loc[Q('2022Q2'), 'results_date'] = pd.Timestamp('2022-08-04')
DD = pd.read_csv(X / 'delivery_dates.csv'); DD = dict(zip(pd.PeriodIndex(DD.quarter, freq='Q'), pd.to_datetime(DD.delivery_release_date)))
G = pd.read_csv(X / 'exec_guidance.csv'); G['given_on'] = pd.to_datetime(G.given_on)
WT = {'form': lambda k: 4.0 if k <= Q('2014Q4') else 2.5, 'w2.5 throughout': lambda k: 2.5, 'w2.0': lambda k: 2.0, 'w3.0': lambda k: 3.0, 'plain count': lambda k: 1.0}


def build(day=22, start='2012Q1', dated=True):
    rows = []
    for q in pd.period_range(start, '2026Q3', freq='Q'):
        if q not in R.index: continue
        fd = DD[q] if dated and q in DD else q.end_time.normalize() + D(day); g = getter(R, fd); rev = lambda k: g('exec_revenue_usd_m', k)
        n = lambda k, w: R.light_jets.get(k, np.nan) + w * R.larger_jets.get(k, np.nan)
        r = dict(quarter=str(q), results_date=R.results_date[q], forecast_date=fd, actual=R.exec_revenue_usd_m[q], light=R.light_jets[q], larger=R.larger_jets[q])
        for f, w in WT.items(): r[f] = rev(q - 4) * n(q, w(q)) / n(q - 4, w(q - 4))
        r['last quarter ratio'] = rev(q - 1) * n(q, WT['form'](q)) / n(q - 1, WT['form'](q - 1))
        r.update(simple(rev, q)); r['S_guid'] = np.nan
        z = G[(G.year == q.year) & (G.given_on <= fd)].dropna(subset=['midpoint_usd_m']).sort_values('given_on')
        if q.quarter == 4 and len(z): r['S_guid'] = z.midpoint_usd_m.iloc[-1] - sum(rev(q - i) for i in (1, 2, 3))
        rows.append(r)
    return pd.DataFrame(rows)


SEEN = ['2015Q4', '2016Q1', '2016Q2', '2016Q3', '2016Q4', '2017Q1', '2017Q2', '2024Q4']
EXTRA = {'outside, without 2018': lambda P: P.out & (P.quarter.str[:4] != '2018'), 'outside, Oct-Dec only': lambda P: P.out & P.quarter.str.endswith('Q4'),
         '2012-2014 (w 4.0)': lambda P: P.quarter < '2015', '2015-2019': lambda P: P.quarter.between('2015', '2020')}
if __name__ == '__main__': report(build(), ['w2.5 throughout', 'w2.0', 'w3.0', 'last quarter ratio', 'plain count'], SEEN, EXTRA, H)
