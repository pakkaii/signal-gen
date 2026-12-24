"""Forward test: saves Pakistan State Oil's quarterly petroleum sales forecast once the quarter's last monthly fuel tonnes are in the news, before its results.
Method: frozen_choices.json. Nothing here is fitted.

    python forecast_live.py --check                              # rebuilds the 13 scored quarters from the saved files; must say "0 differ"
    python forecast_live.py 2026Q4 --find                        # looks up the last month's news in Profit's address list, saves the pages, prints what they say
    python forecast_live.py 2026Q4 --find --page https://mettisglobal.news/...        # adds one Mettis story (that site does not list its newest stories)
    python forecast_live.py 2026Q4 --month 700,1450,640,620,60 --news 2027-01-04      # tonnes in thousands: PSO, industry, petrol, diesel, furnace oil; day of the first news
    python forecast_live.py 2026Q3 --rehearse                    # dry run on saved files: no request, nothing saved

Appends to live_forecasts.csv; never overwrites a saved row. Rs million."""
import argparse, csv, datetime as dt, json, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import numpy as np, pandas as pd
import net
from art import text
from get_mettis import body
net.DEFAULT_GAP = 12
OUT = H / 'live_forecasts.csv'; LIVE = H / 'data/live'; nan = np.nan; LT = dict(ms=1351, hsd=1190, sko=1250); K = ['pso', 'ind', 'ind_ms', 'ind_hsd', 'ind_fo']
S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y', 'S_price']


def table(name, **k): return pd.read_csv(H / name, **k)


def prices(P, end):
    """Average price per litre (before sales tax) and per tonne of furnace oil in each quarter, as in score.py."""
    D = pd.date_range('2017-01-01', end)
    def daily(df, c): s = df.dropna(subset=[c]).set_index('date')[c]; s = s[~s.index.duplicated(keep='last')].sort_index(); return s.reindex(s.index.union(D)).sort_index().ffill().reindex(D)
    G = table('gst.csv', parse_dates=['date']); F = table('fo_prices.csv', parse_dates=['date']).sort_values('date')
    X = pd.DataFrame({k: daily(P, k) / (1 + daily(G, k) / 100) for k in LT}); X['sko'] = X.sko.fillna(X.hsd); h = X.hsd * LT['hsd']; F = F[F.date.isin(D)].copy(); F['ratio'] = F.price.values / h.reindex(F.date).values
    last = pd.Series(F.date.values, index=F.date).groupby(level=0).last().reindex(D).ffill(); k = pd.Series(F.groupby('date').ratio.mean().rolling(8).mean()).reindex(D).ffill()
    X['fo'] = np.where((D - pd.DatetimeIndex(last)).days <= 60, daily(F, 'price'), k * h); return X.groupby(D.to_period('Q')).mean()


def months(extra=None):
    M = table('tonnes.csv', parse_dates=['news_date']); L = table('live_tonnes.csv', parse_dates=['news_date']); M = pd.concat([M, L[~L.month.isin(M.month)]] + ([extra] if extra is not None else []))
    M.index = pd.PeriodIndex(M.month, freq='M'); assert M.index.is_unique; return M


def forecast(p, M, qx):
    R = table('revenue.csv', parse_dates=['results_date', 'public_date']); R.index = pd.PeriodIndex(R.quarter, freq='Q'); l, y, z = p - 1, p - 4, p - 5
    g = M.groupby(M.index.asfreq('Q')); U = g[K].sum(min_count=3)[g.size() == 3]; fd = max(M.news_date[p.asfreq('M', 'end')], R.public_date[l]); v = lambda q: float(R.petroleum[q]) if q in R.index and R.public_date[q] <= fd else nan
    def A(q): u, x = U.loc[q], qx.loc[q]; return (u.ind_ms * x.ms * LT['ms'] + u.ind_hsd * x.hsd * LT['hsd'] + u.ind_fo * x.fo + (u.ind - u.ind_ms - u.ind_hsd - u.ind_fo) * x.sko * LT['sko']) / u.ind
    r = v(l); V = lambda q: U.pso[q] * A(q); have = y in U.index and z in U.index
    return fd, U, dict(form=r * V(p) / V(l), F_tonnes=r * U.pso[p] / U.pso[l], F_yago=v(y) * V(p) / V(y) * (r / v(z)) / (V(l) / V(z)) if have else nan, X_industry=r * U.ind[p] * A(p) / (U.ind[l] * A(l)),
        S_last=r, S_yearago=v(y), S_growth=v(y) * r / v(z), S_avg2y=(v(y) + v(p - 8)) / 2, S_price=r * (qx.ms[p] / qx.ms[l] + qx.hsd[p] / qx.hsd[l]) / 2)


def check():
    M = months(); qx = prices(table('prices.csv', parse_dates=['date']), '2026-12-24'); P = table('periods_first.csv'); n = bad = 0
    for r in P.itertuples():
        fd, U, f = forecast(pd.Period(r.quarter, freq='Q'), M, qx); bad += str(fd.date()) != r.forecast_date; n += 1
        for c, v in f.items(): w = getattr(r, c); n += 1; bad += not (np.isnan(v) and np.isnan(w) or abs(v / w - 1) < 1e-5)
    print(f'{len(P)} quarters rebuilt, {n} values, {bad} differ')


def get(url, dest):
    s, h, b = net.fetch(url, dest, refresh=True)
    if s in (401, 403, 418, 429): sys.exit(f'refused by the server ({s}, {url}): stop, do not retry. Nothing saved')
    if s != 200 or not b: sys.exit(f'{url} answered {s}; nothing saved')
    return b


def find(q, today, page):
    """Finds the news on the quarter's last month in Profit's own address list and saves the pages."""
    after = q.end_time.date(); x = get('https://profit.pakistantoday.com.pk/sitemaps/sitemap-articles-1.xml', LIVE / f'profit_list_{today}.xml').decode('utf-8', 'replace'); E = []
    for a in re.findall(r'<loc>([^<]+)</loc>', x):
        k = re.search(r'/(20\d\d)/(\d\d)/(\d\d)/([^/]+)$', a)
        if k and dt.date(*map(int, k.groups()[:3])) > after: E.append((a, dt.date(*map(int, k.groups()[:3])), k[4]))
    print(len(E), 'stories dated after', after)
    for a, d, s in E:
        if re.search(r'(^|-)(psos?|pakistan-state-oils?)-', s) and re.search(r'(^|-)(profits?|earnings?|results?|dividend|eps|1h|h1|half-year)(-|$)', s): print('  POSSIBLE RESULTS NEWS, open and judge:', d, a)
        if re.search(r'sales-tax|gst', s) and re.search('petrol|fuel|pol-|diesel', s): print('  sales tax on fuel?', d, a)
    W = [(a, d, s) for a, d, s in E if d <= after + dt.timedelta(days=12) and re.search(r'omcs?-(sales|volumes|report|see|record)|oil-sales|petroleum-(product-)?sales|fuel-sales|oil-demand', s) and not re.search('india|iran|saudi|levy|dealer|tax', s)]; saved = []
    for a, d, s in sorted(W, key=lambda w: w[1])[:6]: f = LIVE / f'profit_{d}_{s[:90]}.html'; get(a, f); saved.append((a, d, f))
    if page: assert re.match(r'https://mettisglobal\.news/[^?#]+$', page), 'only a story on mettisglobal.news'; f = LIVE / f'mettis_{today}_{page.split("/")[-1][:90]}.html'; get(page, f); saved.append((page, 'see text', f))
    if not saved: sys.exit("no news on the last month's fuel sales yet; nothing saved")
    for a, d, f in saved:
        t = text(f.read_bytes()); t = body(f.read_bytes()) if f.name.startswith('mettis') else t[max(0, t.find('min read') - 500):t.find('Related Articles')]; print(f'\n## {d} {a}\n   file {f.name}\n{t[:4500]}')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('quarter', nargs='?'); ap.add_argument('--check', action='store_true'); ap.add_argument('--find', action='store_true'); ap.add_argument('--page'); ap.add_argument('--month'); ap.add_argument('--news'); ap.add_argument('--rehearse', action='store_true'); a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8')
    if a.check: return check()
    if not a.quarter: ap.error('give a quarter')
    q, today = pd.Period(a.quarter, freq='Q'), dt.date.today(); LIVE.mkdir(parents=True, exist_ok=True)
    if a.rehearse: fd, U, f = forecast(q, months(), prices(table('prices.csv', parse_dates=['date']), '2026-12-24')); return print('REHEARSAL, nothing saved:', q, 'forecast date', fd.date(), {k: round(float(v)) if v == v else None for k, v in f.items()})
    if today <= q.end_time.date(): sys.exit(f'{q} has not ended; nothing saved')
    if (table('revenue.csv').quarter == str(q)).any(): sys.exit(f'{q} is already in the reported figures; nothing saved')
    if OUT.exists() and any(r['quarter'] == str(q) for r in csv.DictReader(open(OUT, encoding='utf-8'))): sys.exit(f'{q} is already saved; nothing changed')
    if a.find: return find(q, today, a.page)
    if not a.month or not a.news: ap.error('give --month and --news (see --find)')
    v = [float(x) for x in a.month.split(',')]; m = q.asfreq('M', 'end'); news = pd.Timestamp(a.news); assert len(v) == 5, 'five numbers: PSO, industry, petrol, diesel, furnace oil'
    if not m.end_time < news <= pd.Timestamp(today): sys.exit('the news date must be after the month and not in the future; nothing saved')
    t = ' '.join(text(f.read_bytes()) for f in LIVE.glob('*.html') if re.match(r'(mettis|profit)_20', f.name) and f.name.split('_')[1] > str(m.end_time.date())); seen = [any(re.search(rf'(?<![\d.,]){re.escape(s)}(?!\d)', t) for s in (f'{x:,.0f},000', f'{x / 1000:.2f}', f'{x / 1000:.3f}')) for x in v]
    if not all(seen): sys.exit(f'not found in the saved news: {[x for x, s in zip(v, seen) if not s]}. Nothing saved')
    if not 0 <= v[1] - sum(v[2:]) < .15 * v[1] or not .3 < v[0] / v[1] < .65: sys.exit('the numbers do not fit together (petrol, diesel and furnace oil make up nearly all of the industry; PSO is about half of it). Nothing saved')
    n = json.loads(get('https://eklitre.pk/data/notified-prices.json', LIVE / f'eklitre_{today}.json'))['notifications']; P = pd.DataFrame([(d, x, y, z if z is not None else y) for d, x, y, z, *_ in n if d >= '2015-12'], columns=['date', 'ms', 'hsd', 'sko']); P['date'] = pd.to_datetime(P.date)
    if P.date.max() < q.end_time.normalize() - pd.Timedelta(days=20): sys.exit(f'the price file ends on {P.date.max().date()}: too old, nothing saved')
    qx = prices(P, q.end_time.normalize()); o = prices(table('prices.csv', parse_dates=['date']), '2026-12-24').loc[q - 1]; d = (qx.loc[q - 1] / o - 1).abs().max(); print(f'last quarter\'s prices against the saved file: largest difference {d:.2%}')
    if d > .005: sys.exit('the price history has changed: check before saving. Nothing saved')
    E = pd.DataFrame([dict(month=str(m), **dict(zip(K, v)), news_date=news)]); fd, U, f = forecast(q, months(E), qx); assert not any(np.isnan(list(f.values()))), f
    print('tonnes (thousand):\n', U.loc[[q - 4, q - 1, q]].to_string(), '\naverage prices, Rs a litre before sales tax:\n', qx.loc[[q - 4, q - 1, q], ['ms', 'hsd', 'sko']].round(1).to_string())
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), quarter=str(q), forecast_date=str(fd.date()), **{k: round(float(x), 1) for k, x in f.items()}, unit='Rs million', last_month=a.month.replace(',', ' ')); first = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as g: w = csv.DictWriter(g, list(row)); first and w.writeheader(); w.writerow(row)
    print('SAVED', row)


if __name__ == '__main__': main()
