"""Scores the forecast fixed in frozen_choices.json: Orsted's quarterly offshore generation from Energy-Charts offshore wind output in
the UK, Denmark, Germany and the Netherlands. Inputs: data/ec_<country>_<year>.json, reported.csv (figures read through the owner's
Quartr connection with the owner's approval of 18 Dec 2026). Output: quarters.csv, scores.csv."""
import json, glob, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent


def elexon_uk():
    rows = []
    for p in sorted((H/'data/elexon').glob('agws_*.json')):
        for r in json.loads(p.read_text())['data']:
            if r.get('psrType') == 'Wind Offshore': rows.append((r['startTime'], r['quantity']))
    s = pd.Series({pd.Timestamp(t).tz_convert(None): float(q) for t, q in rows}).sort_index()
    e = s*0.5/1000                                     # MW over half an hour, to GWh
    return e.groupby(e.index.to_period('Q')).sum(), s.groupby(s.index.to_period('Q')).size()


def offshore(c):
    if c == 'uk':                                      # Energy-Charts stops splitting UK wind in 2022; Elexon gives GB offshore wind
        q, n = elexon_uk(); full = pd.Series({k: round((k.end_time-k.start_time).total_seconds()/1800) for k in q.index})
        return (q*full/n)[n >= 0.75*full], 1-(n/full)          # scaled up for the missing day in each weekly file
    parts = []
    for p in sorted(glob.glob(str(H/f'data/ec_{c}_*.json'))):
        x = json.loads(open(p).read()); t = pd.to_datetime(x['unix_seconds'], unit='s', utc=True)
        v = next((q['data'] for q in x['production_types'] if q['name'] == 'Wind offshore'), None)
        if v is not None: parts.append(pd.Series(pd.to_numeric(pd.Series(v), errors='coerce').values, index=t))
    s = pd.concat(parts); s = s[~s.index.duplicated()].sort_index()
    step = s.index.to_series().diff().shift(-1).dt.total_seconds().div(3600).clip(upper=1).fillna(0.25)
    e = (s.fillna(0)*step/1000); e.index = e.index.tz_convert(None)
    gap = s.isna().groupby(s.index.tz_convert(None).to_period('Q')).mean()
    q = e.groupby(e.index.to_period('Q')).sum(); n = s.notna().groupby(s.index.tz_convert(None).to_period('Q')).sum()
    keep = n >= 0.75*n.median()                        # added at the 18 Dec 2026 checkpoint: drop quarters with few readings (e.g. the edge hours of a missing year)
    return q[keep[keep].index.intersection(q.index)], gap


SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg4', 'S_avg2y', 'S_growth3', 'S_season']


def build(countries):
    q = {c: offshore(c) for c in countries}; S = sum(v[0] for v in q.values()); gap = max(v[1].max() for v in q.values())
    r = pd.read_csv(H/'reported.csv', parse_dates=['release_date'])
    A = {pd.Period(x, 'Q'): v for x, v in zip(r.quarter, r.gwh)}; REL = {pd.Period(x, 'Q'): d for x, d in zip(r.quarter, r.release_date)}
    out = []
    for p in sorted(A):
        if pd.isna(REL.get(p)) or p-4 not in A or p not in S.index or p-4 not in S.index or p.year < 2019: continue
        rel = REL[p]; known = lambda k: k in A and (pd.isna(REL.get(k)) or REL[k] < rel)
        g = S[p]/S[p-4]; y = A[p-4]
        dr = [(A[k]/A[k-4])/(S[k]/S[k-4]) for k in (p-1, p-2, p-3) if known(k) and k-4 in A and k in S.index and k-4 in S.index]
        row = dict(quarter=str(p), release=rel.date(), actual=A[p], precise=r.set_index('quarter').precision[str(p)] == 'GWh', signal=S[p], signal_growth=g-1, actual_growth=A[p]/y-1,
                   seasonal=y*g*np.mean(dr) if len(dr) == 3 else np.nan, growth_alone=y*g)
        n = p-1; ok = known(n)
        row['S_last'] = A[n] if ok else np.nan
        row['S_yearago'] = y
        row['S_growth'] = y*A[n]/A[n-4] if ok and n-4 in A else np.nan
        row['S_avg4'] = np.mean([A[p-i] for i in range(1, 5)]) if all(known(p-i) for i in range(1, 5)) else np.nan
        row['S_avg2y'] = np.mean([y, A[p-8]]) if p-8 in A else np.nan
        g3 = [A[k]/A[k-4] for k in (p-1, p-2, p-3) if known(k) and k-4 in A]
        row['S_growth3'] = y*np.mean(g3) if len(g3) == 3 else np.nan
        share = [A[k]/np.mean([A[k-i] for i in range(4)]) for k in A if k.quarter == p.quarter and k < p and known(k) and all(k-i in A for i in range(4))]
        row['S_season'] = np.mean([A[p-i] for i in range(1, 5)])*np.mean(share) if share and all(known(p-i) for i in range(1, 5)) else np.nan
        out.append(row)
    return pd.DataFrame(out), gap


def score(d, f):
    d = d.dropna(subset=[f]); miss = lambda c: (d[c]/d.actual-1).abs()*100
    e = miss(f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < miss(c)[k]).sum()), int(k.sum()), round(miss(c)[k].mean(), 2) if k.any() else np.nan)
    ok = [c for c in SIMPLE if res[c][1] >= 0.8*len(d)]; hard = min(ok, key=lambda c: res[c][2])
    return dict(n=len(d), wins_v_hardest=res[hard][0], of=res[hard][1], miss=round(e.mean(), 2), hardest=hard, hardest_miss=res[hard][2], min_wins=min(res[c][0] for c in ok), all=res)


if __name__ == '__main__':
    rows = []
    for cs, lab in [(('uk', 'dk', 'de', 'nl'), 'UK+DK+DE+NL (chosen; UK from Elexon, flawed)'), (('dk', 'de', 'nl'), 'DK+DE+NL (clean data)'), (('uk',), 'UK only (Elexon, flawed)')]:
        d, gap = build(cs)
        if d.empty: print(lab, 'no quarters'); continue
        if 'chosen' in lab: d.to_csv(H/'quarters.csv', index=False); print('largest share of missing readings in any quarter:', round(gap, 4))
        for f in ('seasonal', 'growth_alone'):
            if 'chosen' not in lab and f != 'seasonal': continue
            for v, x in {'all': d, 'outside 2020-23': d[~d.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])], 'last 8': d.dropna(subset=[f]).tail(8)}.items():
                s = score(x, f); rows.append(dict(signal=lab, form=f, view=v, **{k: s[k] for k in s if k != 'all'}))
                print(f"{lab:22} {f:12} {v:16} {s['wins_v_hardest']}/{s['of']}  miss {s['miss']} v {s['hardest_miss']} ({s['hardest']}); fewest wins v any simple {s['min_wins']}")
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
