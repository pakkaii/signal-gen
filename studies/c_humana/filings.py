"""8-K, 10-Q and 10-K filing dates and item numbers from data.sec.gov (no amounts): filings.csv. Prints every 8-K filed between the
15th of a quarter's last month and that quarter's results, with its item codes (2.02 = results, 7.01 = disclosure, 8.01 = other)."""
import json, csv, pathlib, datetime as dt
H = pathlib.Path(__file__).resolve().parent; a = json.load(open(H/'data/sec/submissions.json'))['filings']['recent']; b = json.load(open(H/'data/sec/submissions1.json'))
R = [dict(form=x['form'][i], filed=x['filingDate'][i], accepted=x['acceptanceDateTime'][i], items=x['items'][i], period=x['reportDate'][i]) for x in (a, b) for i in range(len(x['form'])) if x['form'][i] in ('8-K', '8-K/A', '10-Q', '10-K') and x['filingDate'][i] >= '2014-10']
R.sort(key=lambda r: r['accepted']); w = csv.DictWriter(open(H/'filings.csv', 'w', newline=''), list(R[0])); w.writeheader(); w.writerows(R)
for y in range(2015, 2027):
    for q in (1, 2, 3, 4):
        s = f'{y}-{q*3:02}-15'; e = next((r for r in R if r['form'][:3] == '10-' and r['period'][:7] == f'{y}-{q*3:02}'), None)
        res = next((r for r in R if r['form'] == '8-K' and '2.02' in r['items'] and r['filed'] >= f'{y}-{q*3+1:02}-10' ) if q < 4 else (r for r in R if r['form'] == '8-K' and '2.02' in r['items'] and r['filed'] >= f'{y+1}-01-10'), None)
        if not res: print(y, q, 'none'); continue
        print(f'{y}Q{q}', 'results 8-K', res['accepted'][:16], '| 10-Q/K', e and e['accepted'][:16], '| 8-Ks between:', [(r['filed'], r['items']) for r in R if r['form'].startswith('8-K') and s <= r['filed'] < res['filed']])
