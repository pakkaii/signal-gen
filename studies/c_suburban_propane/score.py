"""Scores the forecast fixed in frozen_choices.json: Suburban Propane's retail gallons in the two heating quarters from NOAA's
propane-weighted heating degree days. Inputs: data/lpg_<year>.txt, reported.csv (parse.py). Output: quarters.csv, scores.csv."""
import glob, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
EAST_WEST = ['1', '2', '9']      # census divisions: 1 New England, 2 Middle Atlantic, 9 Pacific


def hdd():
    rows = []
    for p in sorted(glob.glob(str(H/'data/lpg_*.txt'))):
        L = [l.strip() for l in open(p, encoding='utf-8', errors='replace') if '|' in l]
        days = L[0].split('|')[1:]
        for l in L[1:]:
            k = l.split('|'); rows += [(k[0], pd.Timestamp(d), float(v)) for d, v in zip(days, k[1:]) if v.strip() not in ('', '-9999', '-99')]
    d = pd.DataFrame(rows, columns=['region', 'day', 'hdd']).drop_duplicates(['region', 'day']).pivot(index='day', columns='region', values='hdd')
    return d


def regions(d):
    return 'CONUS', EAST_WEST


SIMPLE = ['S_yearago', 'S_growth', 'S_avg2y', 'S_growth3', 'S_growth4']


def build(which='national'):
    d = hdd(); nat, ew = regions(d); s = d[nat] if which == 'national' else d[ew].sum(axis=1)
    r = pd.read_csv(H/'reported.csv', parse_dates=['release_date', 'period_start', 'period_end'])
    r['fq'] = r.fiscal_quarter; r = r.set_index('fq')
    r['hdd'] = [s[a:b].sum() if a >= s.index.min() and b <= s.index.max() else np.nan for a, b in zip(r.period_start, r.period_end)]
    key = lambda fy, q: f'{fy}Q{q}'
    out = []
    for fq in r.index:
        fy, q = int(fq[:4]), int(fq[-1])
        if q not in (1, 2) or fy == 2013: continue
        ya = key(fy-1, q)
        if ya not in r.index: continue
        a = r.loc[fq]; y = r.loc[ya]; rel = a.release_date
        known = r[(r.release_date < rel)]
        g = a.hdd/y.hdd
        # fit on earlier heating quarters announced before this release
        past = []
        for k in known.index:
            kfy, kq = int(k[:4]), int(k[-1])
            if kq in (1, 2) and kfy != 2013 and key(kfy-1, kq) in r.index:
                b0 = r.loc[key(kfy-1, kq)]; past.append((np.log(r.loc[k].hdd/b0.hdd), np.log(r.loc[k].gallons/b0.gallons)))
        P = np.array(past); fit = np.polyfit(P[:, 0], P[:, 1], 1) if len(P) >= 6 else None
        last3 = [k for k in sorted(known.index, key=lambda k: r.loc[k].release_date)[::-1] if int(k[-1]) in (1, 2) and int(k[:4]) != 2013 and key(int(k[:4])-1, int(k[-1])) in r.index][:3]
        dr = [(r.loc[k].gallons/r.loc[key(int(k[:4])-1, int(k[-1]))].gallons)/(r.loc[k].hdd/r.loc[key(int(k[:4])-1, int(k[-1]))].hdd) for k in last3]
        row = dict(quarter=fq, period_start=a.period_start.date(), period_end=a.period_end.date(), release=rel.date(), lead_days=(rel-a.period_end).days,
                   actual=a.gallons, hdd=a.hdd, hdd_growth=g-1, actual_growth=a.gallons/y.gallons-1,
                   fitted=y.gallons*np.exp(fit[1]+fit[0]*np.log(g)) if fit is not None else np.nan, slope=fit[0] if fit is not None else np.nan,
                   seasonal=y.gallons*g*np.mean(dr) if len(dr) == 3 else np.nan)
        kn = sorted(known.index, key=lambda k: r.loc[k].release_date)
        lastq = kn[-1] if kn else None
        def gr(k):
            b = key(int(k[:4])-1, int(k[-1])); return r.loc[k].gallons/r.loc[b].gallons if b in r.index and not (int(k[:4]) == 2013) else np.nan
        row['S_yearago'] = y.gallons
        row['S_growth'] = y.gallons*gr(lastq) if lastq else np.nan
        row['S_avg2y'] = np.mean([y.gallons, r.loc[key(fy-2, q)].gallons]) if key(fy-2, q) in r.index and fy-1 != 2013 else np.nan
        g3 = [gr(k) for k in kn[-3:]]; row['S_growth3'] = y.gallons*np.mean(g3) if len(g3) == 3 and not np.isnan(g3).any() else np.nan
        l4 = kn[-4:]
        try: row['S_growth4'] = y.gallons*sum(r.loc[k].gallons for k in l4)/sum(r.loc[key(int(k[:4])-1, int(k[-1]))].gallons for k in l4) if len(l4) == 4 and all(int(k[:4]) != 2013 for k in l4) else np.nan
        except KeyError: row['S_growth4'] = np.nan
        out.append(row)
    return pd.DataFrame(out)


def score(d, f):
    d = d.dropna(subset=[f]); miss = lambda c: (d[c]/d.actual-1).abs()*100
    e = miss(f); res = {}
    for c in SIMPLE:
        k = d[c].notna(); res[c] = (int((e[k] < miss(c)[k]).sum()), int(k.sum()), round(miss(c)[k].mean(), 2))
    ok = [c for c in SIMPLE if res[c][1] >= 0.8*len(d)]; hard = min(ok, key=lambda c: res[c][2])
    return dict(n=len(d), wins_v_hardest=res[hard][0], of=res[hard][1], miss=round(e.mean(), 2), hardest=hard, hardest_miss=res[hard][2], min_wins=min(res[c][0] for c in ok), all=res)


def views(d):
    o = d[~d.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
    return {'all': d, 'outside 2020-23': o, 'last 8': d.dropna(subset=['fitted']).tail(8)}


if __name__ == '__main__':
    rows = []
    for which, lab in [('national', 'US propane-weighted (chosen)'), ('eastwest', 'New England+Mid-Atl+Pacific (shown)')]:
        d = build(which)
        if which == 'national': d.to_csv(H/'quarters.csv', index=False)
        for f in ('fitted', 'seasonal'):
            if which != 'national' and f != 'fitted': continue
            for v, x in views(d).items():
                s = score(x, f); rows.append(dict(signal=lab, form=f, view=v, **{k: s[k] for k in s if k != 'all'}))
                print(f"{lab:36} {f:9} {v:16} {s['wins_v_hardest']}/{s['of']}  miss {s['miss']} v {s['hardest_miss']} ({s['hardest']}); fewest wins v any simple {s['min_wins']}")
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
