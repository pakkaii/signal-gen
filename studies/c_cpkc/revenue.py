"""Quarterly total revenues (CAD m) of CP / CPKC as first filed in SEC XBRL (frozen_choices.json 'figure').
Input: data/companyfacts.json, data/submissions.json (and data/submissions_*.json pages if present).
Output: revenue.csv with quarter, revenue_mcad, filed (first filing), form, release (results 8-K/6-K date, if found), source."""
import json, pathlib, datetime as dt, sys
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
D = H / 'data'


def facts():
    f = json.load(open(D / 'companyfacts.json', encoding='utf-8'))['facts']['us-gaap']
    rows = []
    for pri, tag in enumerate(['Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax']):
        for u in f.get(tag, {}).get('units', {}).get('CAD', []):
            s, e = dt.date.fromisoformat(u['start']), dt.date.fromisoformat(u['end'])
            n = (e - s).days
            kind = 'Q' if 80 < n < 100 else ('Y' if 355 < n < 372 else None)
            if kind:
                rows.append(dict(tag=tag, pri=pri, kind=kind, end=e, val=u['val'] / 1e6, filed=u['filed'], form=u['form'], accn=u['accn']))
    return pd.DataFrame(rows)


def first(x):
    """earliest filing; within it prefer 'Revenues'."""
    x = x.sort_values(['filed', 'pri'])
    return x.iloc[0]


def releases():
    """dates of 8-K (item 2.02) or 6-K filings, the results releases."""
    out = []
    for p in sorted(D.glob('submissions*.json')):
        j = json.load(open(p, encoding='utf-8'))
        r = j['filings']['recent'] if 'filings' in j else j
        for form, date, items in zip(r['form'], r['filingDate'], r.get('items', [''] * len(r['form']))):
            if form == '8-K' and '2.02' in (items or ''):
                out.append(dt.date.fromisoformat(date))
    return sorted(set(out))


if __name__ == '__main__':
    F = facts()
    rel = releases()
    q = {e: first(g) for e, g in F[F.kind == 'Q'].groupby('end')}
    y = {e: first(g) for e, g in F[F.kind == 'Y'].groupby('end')}
    rows = []
    for e in sorted(set(q) | set(y)):
        per = pd.Period(e, 'Q')
        if e.month == 12 and e in y:
            parts = [q.get(dt.date(e.year, m, d)) for m, d in ((3, 31), (6, 30), (9, 30))]
            if all(p is not None for p in parts):
                r = y[e]
                rows.append(dict(quarter=str(per), revenue_mcad=round(r.val - sum(p.val for p in parts), 3), filed=r.filed, form=r.form,
                                 source=f'year {r.tag} ({r.accn}) less Q1-Q3 first filed'))
                continue
        if e in q:
            r = q[e]
            rows.append(dict(quarter=str(per), revenue_mcad=round(r.val, 3), filed=r.filed, form=r.form, source=f'{r.tag} ({r.accn})'))
    R = pd.DataFrame(rows).drop_duplicates('quarter')
    R = R[R.quarter >= '2014Q1']

    def rel_for(row):
        f = dt.date.fromisoformat(row.filed); qe = pd.Period(row.quarter, 'Q').end_time.date()
        c = [d for d in rel if qe < d <= f and (d - qe).days <= 100]
        return c[0].isoformat() if c else ''
    R['release'] = R.apply(rel_for, axis=1)
    R.to_csv(H / 'revenue.csv', index=False)
    sys.stdout.reconfigure(encoding='utf-8')
    print(R.to_string(index=False))
