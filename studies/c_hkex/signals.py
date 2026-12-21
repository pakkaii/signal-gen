"""Builds turnover_daily.csv (date, turnover_hkd: SEHK total trading value, HKEX securities statistics archive, 2005-2026)
and hibor_daily.csv (date, ir_3m: HKMA daily 3-month HIBOR fixing, 2007-2026; source: HKMA, api.hkma.gov.hk). Prints checks."""
import json, pathlib, re, sys
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf-8')
rows = []
for f in sorted((H/'data'/'turnover').glob('rpt_data_statistics_archive_trading_data_*.json')):
    if int(f.stem[-4:]) < 2009: continue
    j = json.loads(f.read_text(encoding='utf-8-sig'))
    cells = {}
    for t in j['tables']:
        for c in t['body']:
            cells.setdefault(c['row'], {})[c['col']] = c['text']
    for r in cells.values():
        d, v = r.get(0, ''), r.get(2, '')
        if re.fullmatch(r'\d{4}/\d{2}/\d{2}', d) and re.fullmatch(r'[\d,]+', v):
            rows.append(dict(date=d.replace('/', '-'), turnover_hkd=int(v.replace(',', '')), file=f.name))
T = pd.DataFrame(rows).drop_duplicates('date').sort_values('date')
T[['date', 'turnover_hkd']].to_csv(H/'turnover_daily.csv', index=False)
T['q'] = pd.PeriodIndex(T.date, freq='Q')
g = T.groupby('q').agg(days=('date', 'count'), first=('date', 'min'), last=('date', 'max'), adt_bn=('turnover_hkd', lambda s: s.mean()/1e9))
print('turnover days', len(T), T.date.min(), T.date.max())
print(g.tail(8).round(1).to_string())
print('quarters with fewer than 58 trading days:', list(g[g.days < 58].index.astype(str)))
hb = []
for f in sorted((H/'data'/'hibor').glob('hibor_fixing_*.json')):
    hb += json.loads(f.read_text(encoding='utf-8'))['result']['records']
B = pd.DataFrame(hb)[['end_of_day', 'ir_3m']].rename(columns={'end_of_day': 'date'}).drop_duplicates('date').sort_values('date')
B.to_csv(H/'hibor_daily.csv', index=False)
print('HIBOR days', len(B), B.date.min(), B.date.max(), 'missing ir_3m:', int(B.ir_3m.isna().sum()))
