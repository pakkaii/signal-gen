"""Genmab DARZALEX royalty from J&J's DARZALEX sales through the contract bands: frozen_choices.json. Run once; output kept in score_first_run.txt."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import numpy as np, pandas as pd
from trio_score import report, simple, load, getter
X = H / "extraction"; Q = lambda s: pd.Period(s, "Q"); D = lambda n: pd.Timedelta(days=n)
R = load(X / 'genmab_reported.csv'); J = load(X / 'jnj_darzalex.csv', 'jnj_results_date'); G = pd.read_csv(X / 'genmab_guidance.csv'); G['given_on'] = pd.to_datetime(G.given_on)
f = pd.read_csv(X / 'usd_dkk.csv'); FX = pd.Series(f.avg_usd_dkk.values, index=pd.PeriodIndex(f.quarter, freq='Q')); BANDS = [(750, .12), (1500, .13), (2000, .16), (3000, .18), (np.inf, .20)]


def table(y):
    t = lo = 0
    for hi, r in BANDS:
        t += max(0, min(y, hi) - lo) * r; lo = hi
    return t


sales = lambda k: float(J.darzalex_ww_usd_m.get(k, np.nan))


def T(k):
    a = sum(sales(k - i) for i in range(k.quarter)); return np.nan if np.isnan(a) else table(a) - table(a - sales(k))


def build(start='2016Q2'):
    rows = []
    for q in pd.period_range(start, '2026Q3', freq='Q'):
        if q not in R.index or q not in J.index: continue
        fd = J.jnj_results_date[q]; g = getter(R, fd); cur = R.currency[q]
        roy = lambda k: g('darzalex_royalty_m', k) / (FX[k] if k in R.index and R.currency[k] == 'DKK' and cur == 'USD' else 1)
        fx = lambda k: FX[q] / FX[k] if cur == 'DKK' else 1.0
        r = dict(quarter=str(q), results_date=R.results_date[q], forecast_date=fd, actual=R.darzalex_royalty_m[q], currency=cur, jnj_sales=sales(q), table=T(q))
        ratio = lambda k: roy(k) / T(k) * fx(k)
        r['form'] = T(q) * ratio(q - 1); r['year-ago ratio'] = T(q) * ratio(q - 4); r['average ratio, 4 q'] = T(q) * np.mean([ratio(q - i) for i in (1, 2, 3, 4)])
        r['no bands'] = roy(q - 1) * sales(q) / sales(q - 1) * fx(q - 1)
        r.update(simple(roy, q)); r['S_guid'] = np.nan
        z = G[(G.year == q.year) & (G.given_on <= fd) & (G.currency == cur)].dropna(subset=['midpoint_m']).sort_values('given_on')
        if q.quarter == 4 and len(z): r['S_guid'] = z.midpoint_m.iloc[-1] - sum(roy(q - i) for i in (1, 2, 3))
        rows.append(r)
    return pd.DataFrame(rows)


SEEN = ['2025Q1', '2025Q2', '2025Q3', '2026Q1', '2026Q2', '2026Q3']; half = lambda P: P.quarter.str[-1].astype(int) <= 2
EXTRA = {'outside, Jan-Jun': lambda P: P.out & half(P), 'outside, Jul-Dec': lambda P: P.out & ~half(P), '2016-2019': lambda P: P.quarter < '2020'}
if __name__ == '__main__': report(build(), ['year-ago ratio', 'average ratio, 4 q', 'no bands'], SEEN, EXTRA, H)
