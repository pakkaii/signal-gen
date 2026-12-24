"""Loans by country (HUF bn) and network commission (HUF m) from each notice -> notices.csv. Chart columns come from columns.py.
Order of the stacked labels, top to bottom. Loans: Poland, Hungary to 2021Q4; Hungary, Poland, Italy from 2022Q1. Commission: Czechia, Italy or Spain, Poland, Hungary.
The order is checked against the loan volumes by country that the workbooks print later (check_notices.py)."""
import pathlib
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; C = pd.read_csv(H / 'data/columns.csv'); D = pd.read_csv(H / 'dates.csv').query("kind=='measures'").set_index('quarter').date
HAND = pd.read_csv(H / 'hand_columns.csv') if (H / 'hand_columns.csv').exists() else None      # columns the reader could not sort by itself, typed from the page
rows = []
for q in sorted(C.notice.unique()):
    p = pd.Period(q, freq='Q'); r = dict(quarter=q, date=D[q])
    def parts(chart, k):
        if HAND is not None:
            h = HAND[(HAND.notice == q) & (HAND.chart == chart) & (HAND.column == str(k))]
            if len(h): return [float(x) for x in str(h.parts.iloc[0]).split()]
        s = C[(C.notice == q) & (C.chart == chart) & (C.column == str(k))].parts.iloc[0]; return [float(x) for x in str(s).split()]
    for t, k in [('t', p), ('l', p - 1), ('y', p - 4)]:
        v = parts('loans', k); s = 1000 if max(v) > 1000 else 1; v = [x / s for x in v]
        if q >= '2022Q1': hu, pl, it = (v + [0])[:3]
        else: (pl, hu), it = v if len(v) == 2 else (0, v[0]), 0
        r |= {f'hu_{t}': hu, f'pl_{t}': pl, f'it_{t}': it}
    a, b = parts('net', p), parts('net', p - 1); spain = lambda k: str(k) >= '2025Q4' and q >= '2025Q4'
    drop = lambda v, k: [x for i, x in enumerate(v) if not (spain(k) and i == len(v) - 3)]      # Spain sits just above Poland
    a, b = drop(a, p), drop(b, p - 1); n = min(len(a), len(b)); a = a[:1] + a[2:] if (len(a), len(b)) == (4, 3) else a; r |= dict(net_t=sum(a[-2:]) if n == 2 else sum(a), net_l=sum(b[-2:]) if n == 2 else sum(b), net_parts=f'{a} / {b}'); rows.append(r)
N = pd.DataFrame(rows); N.to_csv(H / 'notices.csv', index=False); print(N.to_string())
