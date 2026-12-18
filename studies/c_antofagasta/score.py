"""Scores the forecast fixed in frozen_choices.json: Antofagasta's realised copper price from the World Bank's monthly copper price.
Inputs: data/CMO-Historical-Data-Monthly.xlsx (World Bank Pink Sheet), reported.csv (company figures read through the owner's Quartr
connection with the owner's approval of 18 Dec 2026). Output: periods.csv, scores.csv."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent


def copper():
    d = pd.read_excel(H/'data/CMO-Historical-Data-Monthly.xlsx', 'Monthly Prices', header=None)
    c = [j for j, v in enumerate(d.iloc[4]) if 'Copper' in str(v)][0]
    s = pd.Series(pd.to_numeric(d.iloc[6:, c], errors='coerce').values, index=[pd.Period(str(m).replace('M', '-'), 'M') for m in d.iloc[6:, 0]])
    return s.dropna()/22.0462                                        # dollars a tonne -> cents a pound


SIMPLE = ['S_last', 'S_last2', 'S_avg2', 'S_growth', 'S_latest']      # S_latest added at the 18 Dec 2026 checkpoint: the newest figure of either kind


def build(kind):
    P = copper(); allr = pd.read_csv(H/'reported.csv', parse_dates=['release_date']); r = allr[allr.kind == kind].sort_values('period').reset_index(drop=True)
    months = lambda per: [pd.Period(f'{per[:4]}-{m:02d}', 'M') for m in (range(1, 13) if kind == 'FY' else range(1, 7))]
    out = []
    for i, x in r.iterrows():
        ms = months(x.period); avg = P.reindex(ms).mean(); last = P.get(ms[-1]); prevlast = P.get(ms[0]-1)
        known = r[r.release_date < x.release_date]
        row = dict(period=x.period, release=x.release_date.date(), actual=x.realised, lme_avg=avg, plain=avg)
        if len(known):
            k = known.iloc[-1]; kavg = P.reindex(months(k.period)).mean()
            row['ratio'] = avg*k.realised/kavg
            past = [(P.get(months(q.period)[-1])-P.get(months(q.period)[0]-1), q.realised-P.reindex(months(q.period)).mean()) for _, q in known.iterrows()]
            if len(past) >= 6:
                b = np.polyfit(*zip(*past), 1); row['mtm_fitted'] = avg+b[1]+b[0]*(last-prevlast)
        if len(known): row['S_last'] = known.realised.iloc[-1]
        newest = allr[allr.release_date < x.release_date].sort_values('release_date')
        if len(newest): row['S_latest'] = newest.realised.iloc[-1]
        if len(known) >= 2: row['S_last2'] = known.realised.iloc[-2]; row['S_avg2'] = known.realised.iloc[-2:].mean(); row['S_growth'] = known.realised.iloc[-1]**2/known.realised.iloc[-2]
        out.append(row)
    return pd.DataFrame(out)


def score(d, f, extra=('plain',)):
    d = d.dropna(subset=[f]); miss = lambda c: (d[c]/d.actual-1).abs()*100
    e = miss(f); res = {}
    for c in SIMPLE+list(extra):
        k = d[c].notna(); res[c] = (int((e[k] < miss(c)[k]).sum()), int(k.sum()), round(miss(c)[k].mean(), 2) if k.any() else np.nan)
    ok = [c for c in SIMPLE if res[c][1] >= 0.8*len(d)]; hard = min(ok, key=lambda c: res[c][2])
    return dict(n=len(d), wins_v_hardest=res[hard][0], of=res[hard][1], miss=round(e.mean(), 2), hardest=hard, hardest_miss=res[hard][2],
                v_plain=res['plain'] if f != 'plain' else None, all=res)


if __name__ == '__main__':
    rows = []
    for kind in ('FY', 'H1'):
        d = build(kind); d.to_csv(H/f'periods_{kind}.csv', index=False)
        for f in ('ratio', 'plain', 'mtm_fitted'):
            if f not in d: continue
            views = {'all': d, 'outside 2020-23': d[~d.period.str[:4].isin(['2020', '2021', '2022', '2023'])], 'last 8': d.dropna(subset=[f]).tail(8)}
            for v, x in views.items():
                if x.dropna(subset=[f]).empty: continue
                s = score(x, f); rows.append(dict(kind=kind, form=f, view=v, **{k: s[k] for k in s if k != 'all'}))
                print(f"{kind} {f:10} {v:16} {s['wins_v_hardest']}/{s['of']}  miss {s['miss']} v {s['hardest_miss']} ({s['hardest']}); against the plain copper price: {s['v_plain']}")
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
