"""timing.csv: for each half, when KION printed its revenue, what shows it, and when Weichai printed its own."""
import csv, pathlib
import datetime as dt
H = pathlib.Path(__file__).resolve().parent; K = {r['quarter']: r for r in csv.DictReader(open(H / 'kion.csv', encoding='utf-8'))}; S = {r['period']: r for r in csv.DictReader(open(H / 'segment.csv', encoding='utf-8'))}
with open(H / 'timing.csv', 'w', newline='', encoding='utf-8') as o:
    w = csv.writer(o); w.writerow(['half', 'counted', 'kion_date', 'date_shown_by', 'kion_link', 'weichai_date', 'weichai_time_hk', 'weichai_link', 'lead_days'])
    for y in range(2015, 2027):
        for q, p, n in ((f'{y}Q2', f'{y}H1', f'{y}H1'), (f'{y}Q4', f'FY{y}', f'{y}H2')):
            if p not in S: continue
            a, b = K[q]['release'], S[p]['release']; w.writerow([n, 'no' if 2020 <= y <= 2023 else 'yes', a, K[q]['release_shown_by'], K[q]['link'], b, S[p]['time_hk'], S[p]['link'], (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days])
