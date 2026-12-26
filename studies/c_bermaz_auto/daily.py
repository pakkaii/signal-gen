"""Daily cars of the group's brands under the frozen brand rules (same choices as make_signal.py)."""
import json, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H.parent / 'c_tan_chong_motor/data'; W = json.load(open(H / 'frozen_choices.json', encoding='utf8'))['price_weights_RM_thousand']
WIN = {'Mazda': ('2011-01-01', '2026-12-31'), 'Peugeot': ('2021-02-01', '2023-11-30'), 'Kia': ('2021-04-01', '2025-11-28'), 'Xpeng': ('2024-03-14', '2026-11-16')}; O = []
for y in range(2011, 2027):
    f = D / f'cars_{y}.csv'; d = pd.read_csv(f) if f.exists() else pd.read_parquet(D / f'cars_{y}.parquet'); d = d[d.maker.isin(list(WIN))]
    O.append(pd.DataFrame({'date': pd.to_datetime(d.date_reg), 'maker': d.maker.astype(str), 'model': d.model.astype(str)}))
K = pd.concat(O, ignore_index=True); lo, hi = (pd.to_datetime(K.maker.map(lambda m: WIN[m][i])) for i in (0, 1)); K = K[(K.date >= lo) & (K.date <= hi) & ((K.maker != 'Mazda') | K.model.isin(list(W['Mazda'])))]
p = K.date.dt.to_period('M'); p = p + (-(K.date.dt.month - 1) % 3); K = K.assign(q=p.astype(str), end=p.dt.end_time.dt.normalize())
