"""Live forecast of Embraer's quarterly Executive Aviation revenue in US$ m (frozen_choices.json and frozen_amendment.json, unchanged):
last year's revenue for the same quarter x weighted business jets now / a year ago (light x 1, larger x 2.5).
embraer.com forbids scripted copying, so the owner types the two counts in from Embraer's delivery release:

  python forecast_live.py 2026Q4 --light 30 --larger 24 --posted 2027-01-14 --source "Embraer delivery release, 14 Jan 2027"
  python forecast_live.py --check      reproduces every scored quarter

--light is Phenom jets; --larger is Praetor and any other business jet ("medium"). Adding the results later: extraction/exec_reported.csv."""
import argparse, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import numpy as np, pandas as pd
from live_common import Q, load, simple, guard, save, check
R = load(H / 'extraction/exec_reported.csv'); V = R.exec_revenue_usd_m.astype(float).to_dict()
N = {k: (float(a), float(b)) for k, a, b in zip(R.index, R.light_jets, R.larger_jets)}
w = lambda k, n: n[0] + (4.0 if k < Q('2015Q1') else 2.5) * n[1]


def one(q, n=None):
    v = {k: x for k, x in V.items() if k < q}
    return dict(weighted=w(q, n or N[q]), yearago_weighted=w(q - 4, N[q - 4]), form=v[q - 4] * w(q, n or N[q]) / w(q - 4, N[q - 4]), **simple(v, q))


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('quarter', nargs='?'); a.add_argument('--light', type=int); a.add_argument('--larger', type=int); a.add_argument('--posted'); a.add_argument('--source', default=''); a.add_argument('--check', action='store_true'); o = a.parse_args()
    if o.check: check(one, H, ['form', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y'])
    q = Q(o.quarter); guard(q, R, H)
    if None in (o.light, o.larger, o.posted) or not o.source: sys.exit('give --light, --larger, --posted and --source')
    if (q - 1) not in R.index: sys.exit(f'{q - 1} results are missing; add them first')
    if pd.Timestamp(o.posted) <= q.end_time: sys.exit('--posted is not after the end of the quarter')
    d = one(q, (o.light, o.larger))
    save(dict(quarter=str(q), posted=o.posted, light=o.light, larger=o.larger, weighted=d['weighted'], yearago_weighted=d['yearago_weighted'], form=d['form'], benchmark=d['S_avg2y'], benchmark_is='S_avg2y',
              S_yearago=d['S_yearago'], S_last=d['S_last'], S_growth=d['S_growth'], source=o.source), H)
