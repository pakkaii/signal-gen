"""Quarterly total operating revenue as FIRST FILED in SEC XBRL (us-gaap Revenues, RevenueFromContractWithCustomerExcludingAssessedTax or SalesRevenueNet),
for UP, CSX, NS. For each quarter, the value from the earliest filing that reports it, with that filing's date; the fourth quarter is the
year (earliest 10-K) less the first three quarters (each as first filed), dated to the 10-K. Output: revenue.csv."""
import json, pathlib, datetime as dt, pandas as pd
H = pathlib.Path(__file__).resolve().parent
rows = []
for co in ('UP', 'CSX', 'NS'):
    facts = []
    for c in ('Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax', 'SalesRevenueNet'):
        p = H/'data'/'sec'/f'{co}_{c}.json'
        if not p.exists(): continue
        for u in json.load(open(p, encoding='utf-8'))['units'].get('USD', []):
            if 'start' in u: facts.append(dict(concept=c, start=u['start'], end=u['end'], val=u['val']/1e6, filed=u['filed'], form=u['form']))
    f = pd.DataFrame(facts); f['days'] = (pd.to_datetime(f.end)-pd.to_datetime(f.start)).dt.days
    f = f.sort_values(['filed', 'concept'])                       # earliest filing first; 'Revenues' before the other concept on the same day
    q = f[(f.days > 80) & (f.days < 100)].groupby('end').first().reset_index()
    y = f[(f.days > 350) & (f.days < 380)].groupby('end').first().reset_index()
    Q = {r.end: (r.val, r.filed, r.concept) for r in q.itertuples()}
    for r in y.itertuples():
        e = pd.Timestamp(r.end)
        prior = [k for k in Q if e-pd.Timedelta(days=360) < pd.Timestamp(k) < e-pd.Timedelta(days=20)]
        if r.end not in Q and len(prior) == 3:
            Q[r.end] = (r.val-sum(Q[k][0] for k in prior), r.filed, r.concept+' (year less 3 quarters)')
    for e, (v, fl, c) in sorted(Q.items()):
        p = pd.Period(e, 'Q'); rows.append(dict(company=co, quarter=str(p), revenue_musd=round(v, 1), filed=fl, concept=c))
d = pd.DataFrame(rows); d.to_csv(H/'revenue.csv', index=False)
print(d.groupby('company').quarter.agg(['min', 'max', 'count'])); print(d[d.quarter >= '2026Q1'].to_string(index=False))
