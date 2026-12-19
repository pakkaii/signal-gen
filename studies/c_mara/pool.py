"""Sums MARA Pool's blocks and rewards (subsidy plus fees, extras.reward in satoshis) by calendar month in UTC (and in US Eastern time as
a variant) from the mempool.space pages in data/pool/. Output: pool_monthly.csv. Duplicated blocks across pages are counted once."""
import json, glob, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
b = {}
for p in sorted(glob.glob(str(H/'data/pool/page_*.json'))):
    for x in json.load(open(p, encoding='utf-8')): b[x['height']] = (x['timestamp'], x.get('extras', {}).get('reward'), x.get('extras', {}).get('pool', {}).get('slug'))
d = pd.DataFrame([(h, t, r, s) for h, (t, r, s) in b.items()], columns=['height', 'ts', 'reward_sat', 'slug']).sort_values('height')
assert (d.slug == 'marapool').all(), d.slug.value_counts()
d['utc'] = pd.to_datetime(d.ts, unit='s', utc=True); d['et'] = d.utc.dt.tz_convert('America/New_York')
gaps = d.height.diff().gt(0)
m = d.groupby(d.utc.dt.strftime('%Y-%m')).agg(blocks=('height', 'size'), rewards_btc=('reward_sat', lambda s: s.sum()/1e8), missing_reward=('reward_sat', lambda s: s.isna().sum()))
e = d.groupby(d.et.dt.strftime('%Y-%m')).agg(blocks_et=('height', 'size'), rewards_btc_et=('reward_sat', lambda s: s.sum()/1e8))
m = m.join(e); m.index.name = 'month'; m.to_csv(H/'pool_monthly.csv')
print(len(d), 'blocks from', d.utc.min(), 'to', d.utc.max()); print(m.round(2).to_string())
