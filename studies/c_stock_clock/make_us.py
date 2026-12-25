"""After the freeze: quarterly revenue, cost of sales and stock of the four US members from SEC company facts, first filed values -> figures_us.csv. Fourth quarter = year less nine months, both as first filed."""
import json, pathlib, datetime as dt, sys
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H / 'data/sec'; day = dt.date.fromisoformat
FIRM = {'olympic': 'ZEUS', 'houston_wire': 'HWCC', 'coffee_holding': 'JVA', 'envela': 'ELA'}
REV = ['RevenueFromContractWithCustomerExcludingAssessedTax', 'RevenueFromContractWithCustomerIncludingAssessedTax', 'SalesRevenueNet', 'SalesRevenueGoodsNet', 'Revenues']
COST = ['CostOfGoodsAndServicesSold', 'CostOfGoodsSold', 'CostOfRevenue', 'CostDirectMaterial']                          # the last one: Olympic's 'cost of materials sold' from 2018 on
def month(e): e = day(e); e = e - dt.timedelta(days=7) if e.day <= 7 else e; return f'{e:%Y-%m}'
out = []
for f, t in FIRM.items():
    g = json.load(open(D / f'{t}_facts.json', encoding='utf-8'))['facts']['us-gaap']; s = json.load(open(D / f'{t}_sub.json', encoding='utf-8'))['filings']
    def first(tags):                                                   # {(length class, period): (value, filed, accession)}: earliest filing of the period; tags in order of preference
        X = {}
        for n, k in enumerate(tags):
            for x in g.get(k, {}).get('units', {}).get('USD', []):
                if 'start' not in x or x['form'] not in ('10-Q', '10-K', '10-K/A', '10-Q/A', '10-KT', '10-QT'): continue
                L = round((day(x['end']) - day(x['start'])).days / 30.4)
                if L in (3, 6, 9, 12): X.setdefault((L, month(x['end'])), []).append((x['filed'], n, x['val'], x['accn'], k))
        return {k: min(v) for k, v in X.items()}
    A, B, GP = first(REV), first(COST), first(['GrossProfit'])
    inv = {}
    for x in g['InventoryNet']['units']['USD']: inv.setdefault(month(x['end']), []).append((x['filed'], x['val']))
    r = s['recent']; ev = sorted((r['filingDate'][i], r['form'][i], r['items'][i], r['reportDate'][i]) for i in range(len(r['form'])))
    for (_, p) in sorted({k for k in A if k[0] in (3, 12)} | {k for k in GP if k[0] in (3, 12)}, key=lambda k: k[1]):
        if p < '2010-06': continue
        def get(X):
            n = str(pd.Period(p, 'M') - 3); c = []
            if (12, p) in X and (9, n) in X: a, b = X[12, p], X[9, n]; c.append((a[0], 0, a[2] - b[2], a[4] + ' year less nine months'))
            if (3, p) in X: v = X[3, p]; c.append((v[0], 1, v[2], v[4]))
            if not c: return None
            v = min(c); return v[2], v[0], v[3]                         # whichever was filed first
        a, b, gp = get(A), get(B), get(GP); how = ''
        if a and gp and (not b or abs(a[0] - b[0] - gp[0]) > 1000): how = f'cost = revenue less gross profit tag (cost tag gives {b[0] if b else None})'; b = (a[0] - gp[0], gp[1], 'GrossProfit')
        if not (a and b): print(f, p, 'missing', a, b, gp); continue
        if f == 'houston_wire' and p == '2020-12' and a[0] < 1e6: a, b = (a[0] * 1000,) + a[1:], (b[0] * 1000,) + b[1:]; how = 'typed in thousands in the filing; x 1000'
        end = pd.Period(p, 'M').end_time.date(); filed = max(a[1], b[1])
        e8 = [x for x in ev if x[1].startswith('8-K') and '2.02' in x[2] and str(end) < x[0] <= filed and (day(filed) - day(x[0])).days <= 21]; rel = e8[0][0] if e8 else filed
        i = sorted(inv.get(p, [('', None)]))[0][1]
        out.append(dict(firm=f, period=p, months=3, revenue=a[0], cost=b[0], inventory=i, released=rel, filed=filed, basis='8-K results' if e8 else 'filing', source=f'data.sec.gov company facts {t}: {a[2]}; {b[2]}', note=how))
T = pd.DataFrame(out).drop_duplicates(['firm', 'period']); T.to_csv(H / 'figures_us.csv', index=False)
T['m'] = 1 - T.cost / T.revenue
for f, x in T.groupby('firm'):
    al = [str(p) for p in pd.period_range(x.period.min(), x.period.max(), freq='M')[::3]]; print('\n', f, len(x), 'gaps:', [p for p in al if p not in set(x.period)], 'notes', x.note.ne('').sum(), 'no stock', x.period[x.inventory.isna()].tolist())
    print(x[['period', 'm', 'revenue', 'cost', 'inventory', 'released', 'basis']].round(3).to_string(index=False)) if '--show' in sys.argv else None
