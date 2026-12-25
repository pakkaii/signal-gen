"""Writes timing.csv: per half, Lenovo's notice, Legend's own notice of Lenovo's results on the same day, and Legend's results, all from HKEXnews' title lists."""
import csv
U = 'https://www1.hkexnews.hk'; D = list(csv.DictReader(open('documents.csv', encoding='utf-8'))); K = {r['quarter']: r for r in csv.DictReader(open('lenovo.csv', encoding='utf-8'))}; R = {r['paper']: r for r in csv.DictReader(open('revenue.csv', encoding='utf-8'))}
import datetime as dt; O = []
for i in range(22):
    y, two = 2015 + (i + 1) // 2, i % 2 == 0; k = K[f'{y}Q{4 if two else 2}']; r = R[f'FY{y}' if two else f'{y}H1']; n = [d for d in D if d['kind'] == 'lenovo_notice' and d['date'] == k['release']]
    f = dt.date.fromisoformat(k['release']) + dt.timedelta(1)
    O.append([f'{y}H{2 if two else 1}', k['release'], k['time_hk'], k['notice_link'], n[0]['time_hk'] if n else 'none found', U + n[0]['link'] if n else '', f, r['release'], r['time_hk'], r['link'], (dt.date.fromisoformat(r['release']) - f).days])
with open('timing.csv', 'w', newline='', encoding='utf-8') as o:
    w = csv.writer(o); w.writerow('half,lenovo_date,lenovo_time_hk,lenovo_notice,legend_notice_of_it_time_hk,legend_notice_of_it,forecast_date,legend_results_date,legend_time_hk,legend_results,lead_days'.split(',')); w.writerows(O)
for r in O: print(r[0], r[1], r[2], r[4], r[7], r[8], r[10])
