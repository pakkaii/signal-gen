"""Live forecast of Bermaz Auto's group revenue for November 2026 to January 2027 (RM thousand), from Malaysia's open car register. Frozen form: frozen_choices.json.

  python forecast_live.py --check       rebuilds the scored test and last quarter's car count; must say "0 differ"
  python forecast_live.py --fetch       downloads the register's 2026 and 2027 files (two requests, data.gov.my, CC BY 4.0)
  python forecast_live.py 2027-01       saves the forecast, once, if both files are in hand and January is complete

MAIN = 75% x cars x average revenue per car of the last four quarters + 25% x last quarter's revenue (the tested form).
SIMPLE = last quarter's revenue x (75% x growth in cars + 25%), the plainer form that did slightly better. WEIGHTED = MAIN with cars weighted by price."""
import csv, datetime as dt, json, pathlib, sys
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net
Q = '2027-01'; SH = .75; LIVE = H / 'data/live'; W = json.load(open(H / 'frozen_choices.json', encoding='utf8'))['price_weights_RM_thousand']
WIN = {'Mazda': ('2011-01-01', '2027-12-31'), 'Peugeot': ('2021-02-01', '2023-11-30'), 'Kia': ('2021-04-01', '2025-11-28'), 'Xpeng': ('2024-03-14', '2026-11-16')}
G = pd.read_csv(H / 'registrations.csv', index_col='quarter'); R = pd.read_csv(H / 'revenue.csv', index_col='quarter')
back = lambda q, k: str(pd.Period(q, 'M') - 3 * k)


def forecast(q, U, WT):
    r = lambda k: float(R.loc[back(q, k), 'actual']); u = lambda k: float(G.loc[back(q, k), 'U']); w = lambda k: float(G.loc[back(q, k), 'W']); four = range(1, 5)
    return dict(MAIN=SH * U * sum(map(r, four)) / sum(map(u, four)) + (1 - SH) * r(1), SIMPLE=r(1) * (SH * U / u(1) + 1 - SH),
                WEIGHTED=SH * WT * sum(map(r, four)) / sum(map(w, four)) + (1 - SH) * r(1), last_quarter=r(1), year_ago=r(4), growth=r(4) * r(1) / r(5))


def count(files, months):
    """cars of the group's brands in these months, by the frozen brand rules"""
    d = pd.concat([pd.read_csv(f) if f.suffix == '.csv' else pd.read_parquet(f) for f in files], ignore_index=True); d['date_reg'] = pd.to_datetime(d.date_reg)
    d['maker'] = d.maker.astype(str); d['model'] = d.model.astype(str); d = d[d.date_reg.dt.strftime('%Y-%m').isin(months)]; tot = d.groupby(d.date_reg.dt.strftime('%Y-%m')).size()
    k = d[d.maker.isin(list(WIN))]; k = k[[pd.Timestamp(WIN[m][0]) <= t <= pd.Timestamp(WIN[m][1]) for t, m in zip(k.date_reg, k.maker)]]
    w = pd.Series([W[m].get(x, W[m].get('other')) for m, x in zip(k.maker, k.model)], index=k.index, dtype=float)
    return dict(U=int(w.notna().sum()), W=round(w.sum()), by_brand=k[w.notna()].maker.value_counts().to_dict(), left_out=k[w.isna()].model.value_counts().to_dict(),
                by_month=k[w.notna()].groupby(k.date_reg.dt.strftime('%Y-%m')).size().to_dict(), market=tot.to_dict(), last=d.date_reg.max().date(), deepal=int(d.maker.str.contains('deepal', case=False).sum() + d.model.str.contains('deepal', case=False).sum()))


a = sys.argv[1:]
if a == ['--check']:
    P = pd.read_csv(H / 'data/periods.csv', index_col='quarter'); y = P.index.str[:4].astype(int); P = P[(y < 2020) | (y > 2023)]
    F = {q: forecast(q, float(G.loc[q, 'U']), float(G.loc[q, 'W'])) for q in P.index}; A = P.actual; m = lambda k: 100 * sum(abs(F[q][k] / A[q] - 1) for q in P.index) / len(P)
    c = count([H.parent / 'c_tan_chong_motor/data/cars_2026.csv'], ['2026-08', '2026-09', '2026-10'])
    L.compare(dict(quarters=len(P), MAIN=m('MAIN'), SIMPLE=m('SIMPLE'), last_quarter=m('last_quarter'), won=sum(abs(F[q]['MAIN'] - A[q]) < abs(F[q]['last_quarter'] - A[q]) for q in P.index), biggest_gap=max(abs(F[q]['MAIN'] / P.main[q] - 1) for q in P.index), cars=c['U'], weighted=c['W']),
              dict(quarters=32, MAIN=100 * (P.main / A - 1).abs().mean(), SIMPLE=100 * (P.B_lastratio / A - 1).abs().mean(), last_quarter=100 * (P.A_last / A - 1).abs().mean(), won=25, biggest_gap=0, cars=G.loc['2026-10', 'U'], weighted=G.loc['2026-10', 'W']))
if a == ['--fetch']:
    if dt.date.today() < dt.date(2027, 2, 1): sys.exit('January 2027 is not over; nothing asked')
    for y in (2027, 2026):
        s, b = L.fetch(net, f'https://storage.data.gov.my/transportation/cars_{y}.parquet', LIVE / f'cars_{y}.parquet')
        if s != 200 or b[:4] != b'PAR1': sys.exit(f'{y}: no usable file (answer {s}); try again tomorrow')
        print(y, len(b), 'bytes')
    f = pd.read_parquet(LIVE / 'cars_2027.parquet', columns=['date_reg']); print('last car registered on', pd.to_datetime(f.date_reg).max().date()); sys.exit()
if a != [Q]: sys.exit(__doc__)
L.guard(H, Q, '2027-01-31', '2027-03-07', Q in R.index)
F = [LIVE / 'cars_2026.parquet', LIVE / 'cars_2027.parquet']
if not all(f.exists() for f in F): sys.exit('run --fetch first; nothing saved')
c = count(F, ['2026-11', '2026-12', '2027-01']); print(c)
if c['last'] < dt.date(2027, 1, 29) or c['market'].get('2027-01', 0) < 20000: sys.exit('January is not complete in the register yet; nothing saved')
old = count(F[:1], ['2026-08', '2026-09', '2026-10'])['U']; print('last quarter counted again:', old, 'before:', G.loc['2026-10', 'U'])
if abs(old / G.loc['2026-10', 'U'] - 1) > .02: sys.exit('the register changed last quarter by more than 2%: ask the owner. Nothing saved')
if c['left_out']: print('NOTE: Mazda models not on our list, left out as in the test:', c['left_out'])
if c['deepal']: print('NOTE: Deepal cars are in the register now; the frozen rule does not count them. Tell the owner.')
L.save(H, dict(period=Q, cars=c['U'], register_to=c['last'].isoformat(), **forecast(Q, c['U'], c['W'])), float(R.loc['2026-10', 'actual']))
