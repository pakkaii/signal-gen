"""Live forecast of Genmab's quarterly DARZALEX royalty in US$ m (frozen_choices.json, unchanged): the contract's royalty steps on
Johnson & Johnson's DARZALEX sales, x last quarter's ratio of royalty to that sum.

  python forecast_live.py 2026Q4 --sales 4300 --reported 2027-01-26 --source "link ; link"   saves one row to live_forecasts.csv
  python forecast_live.py --check                                                             reproduces every scored quarter

--sales is the worldwide DARZALEX figure for the quarter alone, in US$ m, exact to the million (never a rounded "4.3 billion").
Before the next quarter: add the reported quarter to extraction/genmab_reported.csv and jnj_darzalex.csv, and any new royalty guidance."""
import argparse, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import numpy as np, pandas as pd
from live_common import Q, load, simple, guard, save, check
R = load(H / 'extraction/genmab_reported.csv'); J = load(H / 'extraction/jnj_darzalex.csv'); X = load(H / 'extraction/usd_dkk.csv').avg_usd_dkk
G = pd.read_csv(H / 'extraction/genmab_guidance.csv'); G['given_on'] = pd.to_datetime(G.given_on); SALES = J.darzalex_ww_usd_m.astype(float).to_dict()


def table(y):
    return .12 * min(y, 750) + .13 * max(0, min(y, 1500) - 750) + .16 * max(0, min(y, 2000) - 1500) + .18 * max(0, min(y, 3000) - 2000) + .20 * max(0, y - 3000)


def one(q, S=SALES, asof=None):
    asof = asof or pd.Timestamp(J.jnj_results_date[q]); usd = q >= Q('2025Q1')
    v = {k: r / (X[k] if usd and k < Q('2025Q1') else 1) for k, r in R.darzalex_royalty_m.astype(float).items() if k < q}
    def T(k):
        y = sum(S[k - i] for i in range(k.quarter)); return table(y) - table(y - S[k])
    d = dict(table=T(q), ratio=v[q - 1] / T(q - 1), form=T(q) * v[q - 1] / T(q - 1) * (1 if usd else X[q] / X[q - 1]), **simple(v, q), S_guid=np.nan)
    z = G[(G.year == q.year) & (G.given_on <= asof) & (G.currency == ('USD' if usd else 'DKK'))].dropna(subset=['midpoint_m']).sort_values('given_on')
    if q.quarter == 4 and len(z): d['S_guid'] = float(z.midpoint_m.iloc[-1]) - sum(v[q - i] for i in (1, 2, 3))
    return d


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('quarter', nargs='?'); a.add_argument('--sales', type=float); a.add_argument('--reported'); a.add_argument('--source', default=''); a.add_argument('--check', action='store_true'); o = a.parse_args()
    if o.check: check(one, H, ['table', 'form', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_guid'])
    q = Q(o.quarter); guard(q, R, H)
    if None in (o.sales, o.reported) or not o.source: sys.exit('give --sales, --reported and --source')
    if (q - 1) not in R.index or (q - 1) not in J.index: sys.exit(f'{q - 1} figures are missing; add them first')
    if pd.Timestamp(o.reported) <= q.end_time: sys.exit('--reported is not after the end of the quarter')
    if not .7 < o.sales / SALES[q - 1] < 1.4: sys.exit(f'{o.sales} is far from last quarter ({SALES[q - 1]}): check it is the quarter alone, in US$ m')
    d = one(q, {**SALES, q: o.sales}, pd.Timestamp(o.reported)); g = not np.isnan(d['S_guid'])
    save(dict(quarter=str(q), jnj_reported=o.reported, jnj_sales_usd_m=o.sales, table=d['table'], ratio=f"{d['ratio']:.4f}", form=d['form'], benchmark=d['S_guid'] if g else d['S_growth'], benchmark_is='guidance' if g else 'S_growth',
              S_growth=d['S_growth'], S_last=d['S_last'], S_yearago=d['S_yearago'], S_avg2y=d['S_avg2y'], source=o.source), H)
