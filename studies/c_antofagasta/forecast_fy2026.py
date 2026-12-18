"""Saves the forecast of Antofagasta's full-year 2026 realised copper price before the company reports (about 16 Feb 2027).
Downloads the World Bank's latest monthly prices (one page and one file, 7 s apart, generic name), checks that December 2026 is in,
then writes forecast_fy2026.csv. The forms are the ones fixed in frozen_choices.json; the side 'provisional pricing' form is the one
to watch. Run:  .venv/Scripts/python -I -X utf8 studies/c_antofagasta/forecast_fy2026.py"""
import sys, re, pathlib, datetime as dt, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import net, score
s, h, b = net.fetch('https://www.worldbank.org/en/research/commodity-markets')
if s != 200: sys.exit(f'World Bank page answered {s}; nothing saved')
L = re.findall(r'https?://[^"\s]+CMO-Historical-Data-Monthly\.xlsx', b.decode('utf-8', 'replace'))
if not L: sys.exit('no monthly prices link on the World Bank page; nothing saved')
s, h, b = net.fetch(L[0], H/'data/CMO-Historical-Data-Monthly.xlsx', refresh=True)
if s == 200: (H/f"data/CMO-Historical-Data-Monthly_{dt.date.today()}.xlsx").write_bytes(b)      # dated copy kept
if s != 200: sys.exit(f'monthly prices file answered {s}; nothing saved')
upd = str(pd.read_excel(H/'data/CMO-Historical-Data-Monthly.xlsx', 'Monthly Prices', header=None).iloc[3, 0])
P = score.copper(); dec = pd.Period('2026-12', 'M')
if dec not in P.index: sys.exit(f'December 2026 copper price not in the file yet ({upd}); nothing saved, try again in a few days')
r = pd.read_csv(H/'reported.csv'); r = r[r.kind == 'FY'].copy(); r['y'] = r.period.astype(int)
yr = lambda y: [pd.Period(f'{y}-{m:02d}', 'M') for m in range(1, 13)]
avg = lambda y: P.reindex(yr(y)).mean(); chg = lambda y: P[pd.Period(f'{y}-12', 'M')]-P[pd.Period(f'{y-1}-12', 'M')]
past = [(chg(y), v-avg(y)) for y, v in zip(r.y, r.realised)]          # every earlier year, as in score.py
b1, b0 = np.polyfit(*zip(*past), 1); a26 = avg(2026); last = r[r.y == 2025].realised.iloc[0]
out = pd.DataFrame([dict(saved_utc=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M'), world_bank_file=upd, period='FY 2026',
                         copper_avg_c_lb=round(a26, 1), dec_to_dec_change_c_lb=round(chg(2026), 1), years_fitted=len(past), fitted_share=round(b1, 3), fitted_constant=round(b0, 1),
                         side_provisional_pricing=round(a26+b0+b1*chg(2026), 1), plain_copper=round(a26, 1), fixed_ratio=round(a26*last/avg(2025), 1),
                         past_miss_side_pct=1.3, note='Side form missed by 1.3% on average in 2012 to 2025 (fitted on earlier years only); compare with the realised price in the FY 2026 results, about 16 Feb 2027')])
out.to_csv(H/'forecast_fy2026.csv', index=False); print(out.T.to_string())
