"""Live forecasts of Labrador Iron Ore Royalty's quarterly revenue in C$ m (frozen_choices.json, unchanged): last quarter's revenue x the change in
(pellet tonnes x pellet price + concentrate tonnes x fines price) x the change in USD/CAD. Saves both fixed lines in one row:
form (Vale's prices, the line of record) and form_wb (World Bank iron ore price for both products).

  python forecast_live.py 2026Q4 --pellets 2600 --concentrate 1200 --tonnes-date 2027-01-20 --pellet-price 135 --fines-price 90 --price-date 2027-02-12
                          --source "links" --fetch      (--fetch gets the Federal Reserve page and, if needed, the World Bank file)
  python forecast_live.py --check                       reproduces every quarter already scored, both lines

Tonnes: IOC SALES in thousand tonnes, 100% basis, quarter alone. Prices: Vale's average realised price, US$/t, quarter alone.
If the new documents print different figures for the quarter before, add --pellets-prev, --concentrate-prev, --pellet-price-prev, --fines-price-prev.
Before the next quarter: add the reported quarter to the files in extraction/."""
import argparse, datetime as dt, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import numpy as np, openpyxl, pandas as pd
from live_common import Q, load, simple, guard, save, check
X = H / 'extraction'; R = load(X / 'lif_reported.csv'); T = load(X / 'rio_ioc.csv'); P = load(X / 'vale_prices.csv'); F = load(X / 'fx_wb.csv')
V = R.revenue_m.astype(float).to_dict(); nan = np.nan
own = lambda D, k, c: float(D.loc[k, c]) if k in D.index and pd.notna(D.loc[k, c]) else nan
first = lambda *z: next((float(x) for x in z if x is not None and x == x), nan)


def value(q, wb, t=None, p=None, w=None):
    """[now, quarter before] of tonnes x price. t, p, w: this quarter's typed tonnes, prices and World Bank averages, each (now, before)."""
    t = t or [(own(T, q, c), first(own(T, q, c + '_prev'), own(T, q - 1, c))) for c in ('pellets_kt', 'concentrate_kt')]
    if wb: p = [w or (own(F, q, 'wb_iron_ore'), own(F, q - 1, 'wb_iron_ore'))] * 2
    else: p = p or [(own(P, q, c), first(own(P, q, c + '_prev'), own(P, q - 1, c))) for c in ('pellet_usd', 'fines_usd')]
    return [sum(a[i] * b[i] for a, b in zip(t, p)) for i in (0, 1)], t


def one(q, wb=False, t=None, p=None, w=None, fx=None):
    v = {k: x for k, x in V.items() if k < q}; (a, b), t = value(q, wb, t, p, w); fx = fx or (own(F, q, 'usd_cad'), own(F, q - 1, 'usd_cad'))
    return {'form': v[q - 1] * a / b * fx[0] / fx[1], 'tonnes only': v[q - 1] * sum(x[0] for x in t) / sum(x[1] for x in t), **simple(v, q)}


def fed(path):
    d = re.findall(r'<th[^>]*>\s*(\d{1,2}-[A-Z]{3}-\d{2})\s*</th>\s*<td[^>]*>\s*([0-9.]+)\s*</td>', pathlib.Path(path).read_text(encoding='utf-8', errors='replace'))
    s = pd.Series([float(x) for _, x in d], index=pd.to_datetime([a for a, _ in d], format='%d-%b-%y')).sort_index(); g = s.groupby(s.index.to_period('Q'))
    return g.mean(), g.count(), s.index.max()


def bank(path):
    S = list(openpyxl.load_workbook(path, read_only=True, data_only=True)['Monthly Prices'].iter_rows(values_only=True)); j = next(i for r in S for i, c in enumerate(r) if isinstance(c, str) and c.startswith('Iron ore, cfr'))
    w = pd.Series({pd.Period(r[0].replace('M', '-'), 'M'): r[j] for r in S if isinstance(r[0], str) and re.fullmatch(r'\d{4}M\d{2}', r[0]) and isinstance(r[j], (int, float))}); g = w.groupby(w.index.asfreq('Q'))
    return g.mean(), g.count()


def bank_file(q, get):
    A = H.parent / 'c_antofagasta/data'
    for f in sorted(A.glob('CMO-Historical-Data-Monthly*.xlsx'), key=lambda f: -f.stat().st_mtime) + sorted((H / 'data').glob('CMO_*.xlsx'), reverse=True):
        if bank(f)[1].get(q, 0) == 3: return f
    if not get: sys.exit(f'no World Bank file on disk covers {q}; add --fetch')
    from net import fetch, DATA
    s, h, b = fetch('https://www.worldbank.org/en/research/commodity-markets'); L = re.findall(r'https?://[^"\s]+CMO-Historical-Data-Monthly\.xlsx', b.decode('utf-8', 'replace'))
    if s != 200 or not L: sys.exit(f'World Bank page answered {s}, link found: {bool(L)}; nothing saved, do not retry')
    f = DATA / f'CMO_{dt.date.today()}.xlsx'; s, h, b = fetch(L[0], f, refresh=True)
    if s != 200 or bank(f)[1].get(q, 0) != 3: sys.exit(f'World Bank file answered {s} or does not cover {q} yet; nothing saved')
    return f


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('quarter', nargs='?'); N = ('pellets', 'concentrate', 'pellet-price', 'fines-price')
    for n in N: a.add_argument('--' + n, type=float); a.add_argument(f'--{n}-prev', type=float)
    for n in ('tonnes-date', 'price-date', 'fed-page'): a.add_argument('--' + n)
    a.add_argument('--source', default=''); a.add_argument('--fetch', action='store_true'); a.add_argument('--check', action='store_true'); o = a.parse_args()
    if o.check:
        bad = 0
        for wb, d in ((False, H), (True, H / 'second_line')):
            try: check(lambda q: one(q, wb), d, ['form', 'tonnes only', 'S_last', 'S_yearago', 'S_growth', 'S_avg2y'])
            except SystemExit as e: bad |= bool(e.code)
        sys.exit(int(bad))
    q = Q(o.quarter); guard(q, R, H); g = lambda n: getattr(o, n.replace('-', '_'))
    if (q - 1) not in R.index: sys.exit(f'{q - 1} revenue is missing; add it first')
    if any(g(n) is None for n in N + ('tonnes-date', 'price-date')) or not o.source: sys.exit('give --pellets --concentrate --tonnes-date --pellet-price --fines-price --price-date --source')
    if min(pd.Timestamp(o.tonnes_date), pd.Timestamp(o.price_date)) <= q.end_time: sys.exit('a date is not after the end of the quarter')
    old = dict(zip(N, (own(T, q - 1, 'pellets_kt'), own(T, q - 1, 'concentrate_kt'), own(P, q - 1, 'pellet_usd'), own(P, q - 1, 'fines_usd'))))
    pair = {n: (g(n), first(g(n + '-prev'), old[n])) for n in N}
    for n, (x, y) in pair.items():
        if not (.4 if n in N[:2] else .6) < x / y < (2.5 if n in N[:2] else 1.6): sys.exit(f'{n} {x} is far from the quarter before ({y}): check units, 100% basis and that it is the quarter alone')
    page = o.fed_page
    if not page:
        if not o.fetch: sys.exit('give --fetch or --fed-page')
        from net import fetch, DATA
        page = DATA / f'h10_ca_{dt.date.today()}.htm'; s, h, b = fetch('https://www.federalreserve.gov/releases/h10/hist/dat00_ca.htm', page, refresh=True)
        if s != 200: sys.exit(f'Federal Reserve answered {s}; nothing saved, do not retry')
    m, c, last = fed(page)
    if last < q.end_time.normalize() - pd.Timedelta(days=4) or c.get(q, 0) < 55: sys.exit(f'exchange rates only reach {last.date()}; nothing saved')
    if abs(m[q - 1] / own(F, q - 1, 'usd_cad') - 1) > 1e-3: sys.exit('last quarter\'s exchange rate differs from the one on file; nothing saved')
    f = bank_file(q, o.fetch); w = bank(f)[0]; t = [pair[n] for n in N[:2]]; p = [pair[n] for n in N[2:]]; fx = (m[q], m[q - 1])
    A, B = one(q, False, t, p, None, fx), one(q, True, t, None, (w[q], w[q - 1]), fx)
    save(dict(quarter=str(q), pellets_kt=o.pellets, concentrate_kt=o.concentrate, tonnes_date=o.tonnes_date, pellet_usd=o.pellet_price, fines_usd=o.fines_price, price_date=o.price_date,
              usd_cad=f'{m[q]:.5f}', usd_cad_prev=f'{m[q - 1]:.5f}', wb_iron_ore=f'{w[q]:.3f}', wb_prev=f'{w[q - 1]:.3f}', form=f"{A['form']:.2f}", form_wb=f"{B['form']:.2f}", tonnes_only=f"{A['tonnes only']:.2f}",
              benchmark=f"{A['S_last']:.2f}", benchmark_is='S_last', S_yearago=f"{A['S_yearago']:.2f}", S_growth=f"{A['S_growth']:.2f}", S_avg2y=f"{A['S_avg2y']:.2f}",
              prev_used='; '.join(f'{n} {pair[n][1]:g}' for n in N), source=o.source), H)
