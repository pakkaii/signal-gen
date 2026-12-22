"""USS auto-auction sales from its own monthly car counts: frozen_choices.json. Run once; output kept in score_first_run.txt."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import numpy as np, pandas as pd
from trio_score import report, simple, load, getter
X = H / "extraction"; Q = lambda s: pd.Period(s, "Q"); D = lambda n: pd.Timedelta(days=n)
R = load(X / 'uss_reported.csv'); G = pd.read_csv(X / 'uss_plan.csv'); G['given_on'] = pd.to_datetime(G.given_on); G['period_end'] = pd.PeriodIndex(pd.to_datetime(G.period_end), freq='Q')
M = pd.read_csv(X / 'uss_monthly.csv'); M.index = pd.PeriodIndex(M.month, freq='M'); FEES = ['consign_fee_m', 'completion_fee_m', 'buyer_fee_m']


def cnt(c, k, n=3): return sum(float(M[c].get(k.asfreq('M', 'start') + i, np.nan)) for i in range(n))


def est(c, k): return cnt(c, k, 2) * cnt(c, k - 4) / cnt(c, k - 4, 2)


def build(day=10, start='2015Q1'):
    rows = []
    for q in pd.period_range(start, '2026Q3', freq='Q'):
        if q not in R.index: continue
        fd = q.end_time.normalize() + D(day); g = getter(R, fd); seg = lambda k: g('segment_sales_m', k)

        def fees(k, con, sold):
            a, b, c = (g(f, k) for f in FEES)
            return a * con / cnt('consigned', k) + (b + c) * sold / cnt('sold', k) + seg(k) - a - b - c
        r = dict(quarter=str(q), results_date=R.results_date[q], forecast_date=fd, actual=R.segment_sales_m[q], consigned=cnt('consigned', q), sold=cnt('sold', q))
        r['form'] = fees(q - 1, r['consigned'], r['sold']); r['year-ago fees'] = fees(q - 4, r['consigned'], r['sold'])
        r['sales x sold only'] = seg(q - 1) * r['sold'] / cnt('sold', q - 1); r['two months only'] = fees(q - 1, est('consigned', q), est('sold', q))
        r.update(simple(seg, q)); r['S_guid'] = r['plan_raised'] = np.nan

        def plan(end, asof):
            for typ, n in (('half', 2), ('year', 4)):
                z = G[(G.period_end == end) & (G.period_type == typ) & (G.given_on <= asof)].dropna(subset=['segment_plan_m']).sort_values('given_on')
                if len(z): return float(z.segment_plan_m.iloc[-1]), n
            return None, 0
        p, n = plan(q, fd)
        if p:
            r['S_guid'] = p - sum(seg(q - i) for i in range(1, n))
            p0, n0 = plan(q - 4, fd - pd.DateOffset(years=1))
            if p0 and n0 == n: r['plan_raised'] = p * sum(seg(q - 4 - i) for i in range(n)) / p0 - sum(seg(q - i) for i in range(1, n))
        rows.append(r)
    return pd.DataFrame(rows)


SEEN = [str(q) for q in pd.period_range('2024Q1', '2026Q3', freq='Q')]
EXTRA = {'2015-2019 (unseen)': lambda P: P.quarter < '2020', 'outside, without 2017Q3-Q4': lambda P: P.out & ~P.quarter.isin(['2017Q3', '2017Q4']),
         'outside, Jan-Mar only': lambda P: P.out & P.quarter.str.endswith('Q1'), 'outside, Apr-Jun only': lambda P: P.out & P.quarter.str.endswith('Q2')}
if __name__ == '__main__':
    P, HARD = report(build(), ['year-ago fees', 'sales x sold only', 'two months only', 'plan_raised'], SEEN, EXTRA, H)
