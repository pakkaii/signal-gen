"""Builds revenue.csv (company, quarter, revenue in US$m as first filed, published) for DraftKings and Rush Street Interactive from data.sec.gov.
Revenue: the earliest-filed 3-month value for each quarter across the company's revenue tags. DraftKings tagged its single revenue line
'RevenueFromContractWithCustomerIncludingAssessedTax' in 2022-2024 filings and '...ExcludingAssessedTax' from 2025 (frozen text named the
latter, else 'Revenues'; the old 2020-21 entity used 'Revenues'); all are the same income-statement line. Q4 = the year less the first
nine months, each as first filed. Published = the results 8-K (item 2.02) filed after the quarter end and within 100 days, else the
10-Q/10-K filing date less one day (flagged)."""
import json, pathlib, sys
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
S = H/'data'/'sec'
sys.stdout.reconfigure(encoding='utf-8')
SRC = {'DKNG': [('dkng_new_companyfacts.json', None), ('dkng_old_Revenues.json', 'concept')],
       'RSI': [('rsi_RevenueFromContractWithCustomerExcludingAssessedTax.json', 'concept')]}
SUB = {'DKNG': ['dkng_new_submissions.json', 'dkng_old_submissions.json'], 'RSI': ['rsi_submissions.json']}
TAGS = ('RevenueFromContractWithCustomerExcludingAssessedTax', 'RevenueFromContractWithCustomerIncludingAssessedTax', 'Revenues')
rows = []
for co, files in SRC.items():
    facts = []
    for f, kind in files:
        j = json.load(open(S/f, encoding='utf-8'))
        if kind == 'concept':
            facts += [dict(x, tag=j['tag']) for x in j['units']['USD']]
        else:
            for t in TAGS:
                if t in j['facts'].get('us-gaap', {}):
                    facts += [dict(x, tag=t) for x in j['facts']['us-gaap'][t]['units']['USD']]
    F = pd.DataFrame(facts); F = F[F.start.notna()]
    F['days'] = (pd.to_datetime(F.end) - pd.to_datetime(F.start)).dt.days
    first = F.sort_values('filed').groupby(['start', 'end'], as_index=False).first()
    q3 = first[first.days.between(85, 95)]; yr = first[first.days.between(360, 370)]; m9 = first[first.days.between(270, 276)]
    val = {pd.Period(r.end, 'Q'): (r.val/1e6, r.filed, r.form, r.tag) for r in q3.itertuples()}
    for r in yr.itertuples():
        q = pd.Period(r.end, 'Q'); nine = m9[m9.end == f'{r.end[:4]}-09-30']
        if q not in val and len(nine):
            n = nine.iloc[0]
            val[q] = ((r.val - n.val)/1e6, max(r.filed, n.filed), r.form, r.tag + ' (year less nine months)')
    sub = []
    for f in SUB[co]:
        rr = json.load(open(S/f, encoding='utf-8'))['filings']['recent']
        sub += [(d, it) for d, fm, it in zip(rr['filingDate'], rr['form'], rr['items']) if fm == '8-K' and '2.02' in (it or '')]
    for q, (v, filed, form, tag) in sorted(val.items()):
        e = q.end_time.date().isoformat(); lim = (q.end_time + pd.Timedelta(days=100)).date().isoformat()
        rel = sorted(d for d, _ in sub if e < d <= min(filed, lim))
        pub, how = (rel[0], '8-K 2.02') if rel else ((pd.Timestamp(filed) - pd.Timedelta(days=1)).date().isoformat(), 'filing date less 1 day')
        rows.append(dict(company=co, quarter=str(q), revenue=round(v, 3), published=pub, date_basis=how, first_filed=filed, form=form, tag=tag))
d = pd.DataFrame(rows).sort_values(['company', 'quarter'])
d.to_csv(H/'revenue.csv', index=False)
print(d[d.quarter >= '2021Q1'].to_string(index=False))
