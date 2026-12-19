"""Scores the form fixed in frozen_choices.json: Malta International Airport's half-year revenue from its own monthly passenger notices.
Inputs: halves.csv (half, revenue_eur_m, published), months.csv (month, pax, published), guidance.csv (published, year, fy_revenue_eur_m).
Output: periods.csv, scores.csv. Misses in percent of the reported revenue."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2', 'S_avg2y']
SEEN = ['2026H1']


def hp(s):  # '2015H1' -> (2015, 1)
    return int(s[:4]), int(s[-1])


def prev(h, n):
    y, k = h; i = y*2+k-1-n; return (i//2, i % 2+1)


def build():
    R = pd.read_csv(H/'halves.csv', parse_dates=['published']); M = pd.read_csv(H/'months.csv', parse_dates=['published'])
    G = pd.read_csv(H/'guidance.csv', parse_dates=['published']) if (H/'guidance.csv').exists() else pd.DataFrame(columns=['published', 'year', 'fy_revenue_eur_m'])
    M['m'] = pd.PeriodIndex(M.month, freq='M')
    A = {hp(h): v for h, v in zip(R.half, R.revenue_eur_m)}; PUB = {hp(h): d for h, d in zip(R.half, R.published)}
    HP = pd.read_csv(H/'halfpax.csv', parse_dates=['sixth_date']) if (H/'halfpax.csv').exists() else None
    def pax(h):
        # Added before scoring, after the extraction showed months with only a growth rate or a half/full-year total:
        # halfpax.csv gives each half's passengers as knowable the day after the sixth month's notice.
        if HP is not None:
            r = HP[HP.half == f'{h[0]}H{h[1]}']
            return (float(r.pax.iloc[0]), r.sixth_date.iloc[0]) if len(r) and pd.notna(r.pax.iloc[0]) else (np.nan, pd.NaT)
        y, k = h; ms = [pd.Period(f'{y}-{(k-1)*6+i:02d}', 'M') for i in range(1, 7)]; x = M.set_index('m')
        return (x.pax.reindex(ms).sum() if all(m in x.index for m in ms) else np.nan), (x.published.reindex(ms).max() if all(m in x.index for m in ms) else pd.NaT)
    out = []
    for h in sorted(A):
        P, pd6 = pax(h)
        fdate = pd6+pd.Timedelta(days=1) if pd.notna(pd6) else PUB[h]-pd.Timedelta(days=1)
        K = {k: v for k, v in A.items() if PUB[k] < fdate}
        Pp = {k: pax(k)[0] for k in [prev(h, i) for i in (1, 2, 3)]}
        row = dict(half=f'{h[0]}H{h[1]}', published=PUB[h].date(), forecast_date=fdate.date() if pd.notna(fdate) else None, actual=A[h], pax=P,
                   lead_days=(PUB[h]-fdate).days if pd.notna(fdate) else np.nan)
        h1, h2, h3 = prev(h, 1), prev(h, 2), prev(h, 3)
        d = (K[h1]/K[h3])/(Pp[h1]/Pp[h3]) if h1 in K and h3 in K and not np.isnan(Pp[h1]) and not np.isnan(Pp[h3]) else np.nan
        row['form'] = K[h2]*P/Pp[h2]*d if h2 in K and not np.isnan(P) and not np.isnan(Pp[h2]) and not np.isnan(d) else np.nan
        row['form_d1'] = K[h2]*P/Pp[h2] if h2 in K and not np.isnan(P) and not np.isnan(Pp[h2]) else np.nan
        row['S_last'] = K.get(h1, np.nan); row['S_yearago'] = K.get(h2, np.nan)
        row['S_growth'] = K[h2]*K[h1]/K[h3] if h2 in K and h1 in K and h3 in K else np.nan
        row['S_avg2'] = (K[h1]+K[h2])/2 if h1 in K and h2 in K else np.nan
        h4 = prev(h, 4); row['S_avg2y'] = (K[h2]+K[h4])/2 if h2 in K and h4 in K else np.nan
        g = G[(G.published < fdate) & (G.year == h[0])] if pd.notna(fdate) else G.iloc[0:0]
        if h[1] == 2 and len(g) and (h[0], 1) in K:
            row['guidance'] = g.sort_values('published').fy_revenue_eur_m.iloc[-1]-K[(h[0], 1)]
        else: row['guidance'] = np.nan
        out.append(row)
    return pd.DataFrame(out)


def pm(x, c): return (x[c]-x.actual).abs()/x.actual*100


def score(d, f, hard):
    d = d.dropna(subset=[f]); e = pm(d, f); res = {}
    for c in SIMPLE+['guidance']:
        k = d[c].notna(); res[c] = (int((e[k] < pm(d, c)[k]).sum()), int(k.sum()), round(pm(d, c)[k].mean(), 2) if k.any() else np.nan)
    k = d[hard].notna()
    return dict(n=len(d), wins=res[hard][0], of=res[hard][1], miss=round(e[k].mean(), 2), hard_miss=res[hard][2], all=res)


if __name__ == '__main__':
    d = build(); d.to_csv(H/'periods.csv', index=False, float_format='%.6g')
    print(d[['half', 'published', 'forecast_date', 'lead_days', 'actual', 'pax', 'form', 'S_yearago', 'S_growth', 'guidance']].round(1).to_string(index=False))
    pre = d.iloc[:-8].dropna(subset=['form']+SIMPLE)
    hard = min(SIMPLE, key=lambda c: pm(pre, c).mean())
    print(f'\nHardest simple forecast, fixed on {len(pre)} halves before the last 8: {hard} ({pm(pre, hard).mean():.2f}%)')
    out = lambda x: x[~x.half.str[:4].isin(['2020', '2021', '2022', '2023'])]
    rows = []
    for f in ('form', 'form_d1'):
        L8 = d.dropna(subset=[f]).tail(8)
        for v, x in {'all': d, 'outside 2020-23': out(d), 'outside, H1': out(d)[out(d).half.str.endswith('H1')], 'outside, H2': out(d)[out(d).half.str.endswith('H2')],
                     'outside, before the last 8': out(d[~d.half.isin(L8.half)]), 'last 8': L8, 'last 8 not seen': L8[~L8.half.isin(SEEN)]}.items():
            if x.dropna(subset=[f]).empty: continue
            s = score(x, f, hard); rows.append(dict(form=f, view=v, hardest=hard, **{k: s[k] for k in s if k != 'all'}))
            print(f"{f:8} {v:28} {s['wins']}/{s['of']} v {hard}; miss {s['miss']}% v {s['hard_miss']}%; v guidance {s['all']['guidance']}")
            if f == 'form' and v == 'outside 2020-23': print('      every simple:', s['all'])
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
