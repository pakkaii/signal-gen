# lists results filings (8-K item 2.02) and 10-Q/10-K dates from the SEC submissions file. No figures.
import json
d=json.load(open('data/sec/submissions.json',encoding='utf8'))
print(d['filings']['files'])
r=d['filings']['recent']
n=len(r['form'])
for i in range(n):
    if r['form'][i] in('10-Q','10-K','10-K405') or (r['form'][i]=='8-K'):
        print(r['form'][i],r['filingDate'][i],r['reportDate'][i],r['acceptanceDateTime'][i],r['items'][i],r['accessionNumber'][i])
