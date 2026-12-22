"""Shared scoring for the tests of 22 December 2026 (USS, Genmab, Embraer business jets). Written before any figure was seen.
report(P, sides, seen, extra, here): P has one row per scored quarter with columns quarter, results_date, forecast_date, actual,
form, S_last, S_yearago, S_growth, S_avg2y, S_guid (blank where none) and the side forms."""
import numpy as np, pandas as pd
S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']


def miss(d, c): return (d[c] - d.actual).abs() / d.actual.abs() * 100


def report(P, sides, seen, extra, here):
    P = P.dropna(subset=['form', 'actual']).reset_index(drop=True).copy()
    P['lead'] = (pd.to_datetime(P.results_date) - pd.to_datetime(P.forecast_date)).dt.days
    yr = P.quarter.str[:4].astype(int); P['out'] = ~yr.between(2020, 2023); P['last8'] = P.index >= len(P) - 8; P['seen'] = P.quarter.isin(seen)
    pre = P[P.out & ~P.last8].dropna(subset=S); where = 'before the last 8, outside 2020-23'
    if len(pre) < 8: pre = P[~P.last8].dropna(subset=S); where = 'before the last 8, all years'
    hm = {s: round(miss(pre, s).mean(), 2) for s in S}; HARD = min(hm, key=hm.get)
    print(f'{len(P)} quarters scored, {P.quarter.iloc[0]} to {P.quarter.iloc[-1]}; {P.out.sum()} outside 2020-23')
    print(f'hardest simple forecast ({len(pre)} quarters {where}): {HARD}', hm)
    g = P[P.out & P.S_guid.notna() & P[HARD].notna()]; use = False   # same quarters for both (fixed after the Genmab review; first runs kept)
    if len(g):
        a, b = miss(g, 'S_guid').mean(), miss(g, HARD).mean(); use = bool(a < b)
        print(f'guided quarters outside 2020-23: {len(g)}; guidance miss {a:.2f}, {HARD} {b:.2f} -> bar there is', 'guidance' if use else HARD)
    P['bar'] = np.where(P.S_guid.notna() & use, P.S_guid, P[HARD]); P['bar_is'] = np.where(P.S_guid.notna() & use, 'guidance', HARD)
    V = {'outside 2020-23': P.out, 'last 8': P.last8, 'outside, before last 8': P.out & ~P.last8, 'outside, not seen': P.out & ~P.seen,
         'last 8, not seen': P.last8 & ~P.seen, 'all': P.out | ~P.out, '2020-23': ~P.out, **{k: f(P) for k, f in extra.items()}}

    def rec(f, s, mk):
        d = P[mk].dropna(subset=[f, s]); a, b = miss(d, f), miss(d, s)
        return dict(wins=int(((a < b) & (d.lead > 0)).sum()), of=len(d), miss=a.mean(), rival=b.mean())
    out = []
    for s in ['bar', HARD, 'S_guid'] + [x for x in S if x != HARD]:
        print(f'\n== against {s}\n{"":34}' + ''.join(f'{f[:21]:>23}' for f in ['form'] + sides))
        for n, mk in V.items():
            line = f'{n:34}'
            for f in ['form'] + sides:
                r = rec(f, s, mk); out.append(dict(against=s, view=n, forecast=f, **r))
                line += f"{r['wins']:>5}/{r['of']:<3}{r['miss']:6.2f} v{r['rival']:6.2f}" if r['of'] else f'{"-":>23}'
            print(line)
    o, l = rec('form', 'bar', P.out), rec('form', 'bar', P.last8)
    share = o['wins'] / o['of']
    v = 'meets every bar' if share >= .7 and o['of'] >= 12 and l['wins'] >= 5 and o['miss'] < o['rival'] and l['miss'] < l['rival'] else \
        'caution' if o['miss'] <= .9 * o['rival'] and share >= .5 else 'skip'
    print(f"\nBAR: outside {o['wins']}/{o['of']} = {share:.0%}, last 8 {l['wins']}/{l['of']}, miss {o['miss']:.2f} v {o['rival']:.2f} -> {v} (before any cap in frozen_choices.json)")
    print('lead days: shortest', P.lead.min(), 'median', P.lead.median(), '; quarters with no lead:', list(P[~(P.lead > 0)].quarter))
    t = P[['quarter', 'lead', 'actual', 'form', 'bar', 'bar_is', 'S_guid']].copy()
    for c in ['form', 'bar']: t[c + ' %'] = (P[c] / P.actual - 1) * 100
    t['won'] = np.where((miss(P, 'form') < miss(P, 'bar')) & (P.lead > 0), 'yes', ''); t['seen'] = np.where(P.seen, 'seen', '')
    print('\n' + t.round(2).to_string(index=False))
    P.to_csv(here / 'periods.csv', index=False, float_format='%.6g'); pd.DataFrame(out).to_csv(here / 'scores.csv', index=False, float_format='%.6g')
    return P, HARD


def simple(val, q):
    """The four simple forecasts; val(k) gives the figure of quarter k if public on the forecast date, else nan."""
    return dict(S_last=val(q - 1), S_yearago=val(q - 4), S_growth=val(q - 4) * val(q - 1) / val(q - 5), S_avg2y=(val(q - 4) + val(q - 8)) / 2)


def load(path, date='results_date'):
    R = pd.read_csv(path); R[date] = pd.to_datetime(R[date]); R.index = pd.PeriodIndex(R.quarter, freq='Q'); return R


def getter(R, fd, date='results_date'):
    """Value of a column for a quarter, only if that quarter's results were out on the forecast date."""
    def g(c, k): return float(R.loc[k, c]) if k in R.index and pd.notna(R.loc[k, c]) and pd.notna(R.loc[k, date]) and R.loc[k, date] <= fd else np.nan
    return g
