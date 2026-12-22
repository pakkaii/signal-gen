"""Forward test on MARA's quarterly 'BTC Produced' (frozen_quarterly.json): MARA Pool's block rewards in the quarter x the last published
quarter's ratio of BTC produced to pool rewards. Appends to live_forecasts.csv; never overwrites a saved row.

  python forecast_live.py 2026Q4 --fetch   page MARA Pool's newest blocks from the mempool.space API (7 s apart) back to the newest block
                                           already saved in data/pool/, then save the forecast (only if the quarter has ended)
  python forecast_live.py 2026Q3 --dry     from the saved blocks only, printed (check against quarterly_reported.csv)

Quarterly figures for earlier quarters come from quarterly_reported.csv (add each new letter's figure there when it is published)."""
import argparse, csv, datetime as dt, glob, json, pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import net
D = net.DATA
API = 'https://mempool.space/api/v1/mining/pool/marapool/blocks'


def blocks():
    b = {}
    for p in sorted(glob.glob(str(D/'pool'/'*.json'))):
        for x in json.load(open(p, encoding='utf-8')):
            b[x['height']] = (x['timestamp'], x.get('extras', {}).get('reward'), x.get('extras', {}).get('pool', {}).get('slug'))
    d = pd.DataFrame([(h, t, r, s) for h, (t, r, s) in b.items()], columns=['height', 'ts', 'reward_sat', 'slug'])
    assert (d.slug == 'marapool').all()
    d['utc'] = pd.to_datetime(d.ts, unit='s', utc=True)
    return d


def fetch_new():
    top = blocks().height.max(); url = API; i = 0
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d')
    while True:
        p = D/'pool'/f'live_{stamp}_{i:03d}.json'
        s, h, b = net.fetch(url, p, refresh=True)
        if s in (401, 403, 429): sys.exit(f'mempool.space refused ({s}); not retried')
        if s != 200: sys.exit(f'mempool.space answered {s}; stopped')
        page = json.loads(b)
        if not page: break
        lo = min(x['height'] for x in page)
        print('page', i, len(page), 'lowest height', lo, flush=True)
        if lo <= top: break
        url = f'{API}/{lo}'; i += 1


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(); a.add_argument('quarter'); a.add_argument('--fetch', action='store_true'); a.add_argument('--dry', action='store_true'); o = a.parse_args()
    q = pd.Period(o.quarter, 'Q')
    if o.fetch: fetch_new()
    d = blocks(); d['q'] = d.utc.dt.tz_localize(None).dt.to_period('Q')
    pool = d.groupby('q').agg(blocks=('height', 'size'), rewards=('reward_sat', lambda s: s.sum()/1e8), missing=('reward_sat', lambda s: s.isna().sum()))
    newest = d.utc.max()
    R = pd.read_csv(H/'quarterly_reported.csv'); R['q'] = R.quarter.map(lambda s: pd.Period(s, 'Q'))
    now = pd.Timestamp.now(tz='UTC')
    known = R[pd.to_datetime(R.published).dt.tz_localize('UTC') < (now if not o.dry else q.end_time.tz_localize('UTC') + pd.Timedelta(days=2))]
    A = dict(zip(known.q, known.btc_produced))
    if q in A and not o.dry: sys.exit(f'MARA has already published {q}: too late, nothing saved')
    if not o.dry and newest < q.end_time.tz_localize('UTC'): sys.exit(f'{q} has not ended on chain yet (newest block {newest}); run again later')
    k = max(x for x in A if x < q)
    ratio = A[k] / pool.loc[k, 'rewards']
    row = dict(run_utc=now.isoformat(timespec='seconds'), quarter=str(q), newest_block_utc=newest.isoformat(), pool_blocks=int(pool.loc[q, 'blocks']),
               pool_rewards_btc=round(pool.loc[q, 'rewards'], 4), missing_rewards=int(pool.loc[q, 'missing']), ratio_quarter=str(k), ratio=round(ratio, 6),
               form=round(pool.loc[q, 'rewards'] * ratio, 1), S_last=A[k], S_yearago=A.get(q-4, ''),
               S_growth=round(A[q-4]*A[k]/A[k-4], 1) if k == q-1 and q-4 in A and k-4 in A else '',
               S_avg4=round(np.mean([A[q-i] for i in range(1, 5)]), 1) if all(q-i in A for i in range(1, 5)) else '')
    for kk, v in row.items(): print(f'{kk:18} {v}')
    if o.dry:
        act = R.set_index('q').btc_produced.get(q)
        if act is not None: print(f'actual {act}: form miss {(row["form"]/act - 1)*100:+.2f}%, S_last miss {(row["S_last"]/act - 1)*100:+.2f}%')
        print('dry run: nothing saved'); return
    p = H/'live_forecasts.csv'
    if p.exists() and str(q) in set(pd.read_csv(p).quarter.astype(str)): sys.exit(f'{q} already saved; not overwritten')
    new = not p.exists()
    with open(p, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
    print('appended to', p.name)


if __name__ == '__main__':
    main()
