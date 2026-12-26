"""Opening readings for the two plants bought in mid-quarter: April-to-date output on the day before ownership (files of 5 March 2025 and 5 August 2026),
and when each quarter-end file was last changed (from the Adani study's download log)."""
import csv, json, pathlib, pandas as pd, stations
H = pathlib.Path(__file__).resolve().parent
E = {'Mahanadi': ('2025-03-06', 'dgr2_2025-03-05.xls'), 'Bandakhar': ('2026-08-06', 'dgr2_2026-08-05.xls')}; out = {}
for k, (d, f) in E.items():
    v = stations.read(H/'data/dgr_extra'/f)[k]; out[k] = dict(first_day=d, april_to_date_day_before=round(float(v[0]), 2), row=v[2]); print(k, d, v)
(H/'extra_dates.json').write_text(json.dumps(out, indent=1))
rows = {}
for r in csv.reader(open(H.parent/'c_adani_power/requests_log.csv', encoding='utf8')):
    if 'dgr2-' in r[3] and r[4] == '200': d = pd.Timestamp(r[3][-14:-4]); rows.setdefault(str(d.to_period('Q')), pd.to_datetime(r[6]).strftime('%Y-%m-%d'))
pd.DataFrame(sorted(rows.items()), columns=['quarter', 'last_changed']).to_csv(H/'file_dates.csv', index=False); print(len(rows))
