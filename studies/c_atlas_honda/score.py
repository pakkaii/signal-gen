"""Atlas Honda's net sales from PAMA's count of Honda motorcycles: frozen_choices.json. Run once; output kept in score_first_run.txt."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import numpy as np, pandas as pd
from trio_score import report, simple, load, getter
R = load(H / 'extraction/atlas_reported.csv'); u = pd.read_csv(H / 'extraction/units_monthly.csv'); U = dict(zip(u.month, u.units.astype(float)))
n = lambda k, m=3: sum(U.get(str(k.asfreq('M', 'start') + i), np.nan) for i in range(m))


def build(day):
    rows = []
    for q in pd.period_range('2015Q3', '2026Q3', freq='Q'):
        if q not in R.index: continue
        fd = (q.end_time.normalize() + pd.Timedelta(days=day)); g = getter(R, fd); v = lambda k: g('net_sales_m', k); per = lambda k: v(k) / n(k)
        r = dict(quarter=str(q), results_date=R.results_date[q], forecast_date=fd, actual=R.net_sales_m[q], bikes=n(q), form=n(q) * per(q - 1))
        r['year-ago x change'] = n(q) * per(q - 4) * per(q - 1) / per(q - 5); r['year-ago per bike'] = n(q) * per(q - 4); r['two months'] = v(q - 1) * n(q, 2) / n(q - 1, 2)
        r.update(simple(v, q)); r['S_guid'] = np.nan; rows.append(r)
    return pd.DataFrame(rows)


SEEN = ['2025Q2', '2026Q2', '2026Q3']
EXTRA = {'2015-2019': lambda P: P.quarter < '2020', '2024 on': lambda P: P.quarter >= '2024'}
if __name__ == '__main__':
    P, HARD = report(build(12), ['year-ago x change', 'year-ago per bike', 'two months'], SEEN, EXTRA, H)
    for day in (15, 20):
        d = build(day).dropna(subset=['form', 'actual']); d = d[~d.quarter.str[:4].astype(int).between(2020, 2023)].dropna(subset=[HARD])
        lead = (pd.to_datetime(d.results_date) - pd.to_datetime(d.forecast_date)).dt.days
        print(f'\nif PAMA posted on day {day}: {int((((d.form - d.actual).abs() < (d[HARD] - d.actual).abs()) & (lead > 0)).sum())}/{len(d)} outside 2020-23; shortest lead {lead.min()} days')
