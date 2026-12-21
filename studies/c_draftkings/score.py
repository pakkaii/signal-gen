"""Scores the form fixed in frozen_choices.json for DraftKings (DKNG) and Rush Street Interactive (RSI). Written before any state or revenue
figure was seen. Inputs: ggr_quarterly.csv (company, component, quarter, ggr; complete quarters only), revenue.csv (company, quarter, revenue,
published). Outputs: periods.csv, scores.csv. A quarter with no lead counts as a loss.
  Rev_q = Rev_{q-4} x G_q/G_{q-4} x drift;  drift = median over k=q-1..q-4 of (Rev_k/Rev_{k-4}) / (G_k/G_{k-4}) (components in both)."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
SIMPLE = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']
P = lambda s: pd.Period(s, 'Q')


def gratio(G, a, b):
    """covered GGR in quarter a over quarter b, over components present in both"""
    x, y = G.get(a, {}), G.get(b, {})
    common = sorted(set(x) & set(y))
    return (sum(x[c] for c in common) / sum(y[c] for c in common), common) if common and sum(y[c] for c in common) > 0 else (np.nan, [])


def build():
    Gq = pd.read_csv(H/'ggr_quarterly.csv'); Rv = pd.read_csv(H/'revenue.csv', parse_dates=['published'])
    rows = []
    for co in sorted(Rv.company.unique()):
        G = {}
        for r in Gq[Gq.company == co].itertuples():
            G.setdefault(P(r.quarter), {})[r.component] = r.ggr
        R = Rv[Rv.company == co].copy(); R['q'] = R.quarter.map(P)
        A = dict(zip(R.q, R.revenue)); PUB = dict(zip(R.q, R.published))
        for q in sorted(A):
            if q < P('2023Q1'): continue
            fdate = q.end_time.normalize() + pd.Timedelta(days=25)
            K = {k: v for k, v in A.items() if PUB[k] < fdate}
            g, comps = gratio(G, q, q-4)
            ch = []
            for k in (q-1, q-2, q-3, q-4):
                gk, _ = gratio(G, k, k-4)
                if k in K and k-4 in K and pd.notna(gk): ch.append((K[k]/K[k-4]) / gk)
            drift, dflag = (float(np.median(ch)), '') if len(ch) >= 2 else (1.0, 'drift=1 (fewer than 2 ratios)')
            gny, _ = gratio({k: {c: v for c, v in d.items() if c.startswith('NY')} for k, d in G.items()}, q, q-4)
            base = K[q-4] * g if q-4 in K else np.nan
            row = dict(company=co, quarter=str(q), published=PUB[q].date(), forecast_date=fdate.date(), lead_days=(PUB[q]-fdate).days,
                       actual=A[q], components=';'.join(comps), g_ratio=g, drift=drift, drift_n=len(ch), flag=dflag,
                       form=base*drift, form_d1=base, form_NY=K[q-4]*gny*drift if q-4 in K else np.nan,
                       S_last=K[max(K)] if K else np.nan, S_yearago=K.get(q-4, np.nan),
                       S_growth=K[q-4]*K[q-1]/K[q-5] if all(x in K for x in (q-1, q-4, q-5)) else np.nan,
                       S_avg2y=(K[q-4]+K[q-8])/2 if q-4 in K and q-8 in K else np.nan)
            rows.append(row)
    return pd.DataFrame(rows)


def pm(x, c): return (x[c]-x.actual).abs()/x.actual*100


def score(d, f, hard):
    """hard: a column name, or a dict company -> column"""
    d = d.dropna(subset=[f, 'actual']).copy()
    d['_h'] = [r[hard[r.company]] if isinstance(hard, dict) else r[hard] for _, r in d.iterrows()]
    d = d.dropna(subset=['_h'])
    e, eh = pm(d, f), (d._h - d.actual).abs()/d.actual*100
    return dict(wins=int(((e < eh) & (d.lead_days > 0)).sum()), of=len(d), miss=round(e.mean(), 2) if len(d) else np.nan,
                hard_miss=round(eh.mean(), 2) if len(d) else np.nan, no_lead=int((d.lead_days <= 0).sum()))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d = build(); d.to_csv(H/'periods.csv', index=False, float_format='%.6g')
    out = lambda x: x[x.quarter >= '2024Q1']
    hard = {}
    for co, x in d.groupby('company'):
        sc = x.dropna(subset=['form', 'actual'])
        pre = x[~x.quarter.isin(sc.quarter.tail(8))].dropna(subset=['form', 'actual'] + SIMPLE)
        fix = out(pre) if len(out(pre)) >= 8 else pre
        hard[co] = min(SIMPLE, key=lambda c: pm(fix, c).mean()) if len(fix) else 'S_last'
        print(f'{co}: hardest simple forecast {hard[co]} (fixed on {len(fix)} quarters): ' + ', '.join(f'{c} {pm(fix, c).mean():.2f}%' for c in SIMPLE))
        t = x[['quarter', 'lead_days', 'components', 'drift', 'drift_n']].copy()
        for c in ['form', 'form_d1', hard[co], 'S_last']:
            t[c + '%'] = ((x[c]-x.actual)/x.actual*100).round(1)
        print(t.to_string(index=False))
    rows = []
    for f in ('form', 'form_d1', 'form_NY'):
        for co in sorted(d.company.unique()) + ['pooled']:
            x = d if co == 'pooled' else d[d.company == co]
            L8 = pd.concat([g.dropna(subset=[f]).tail(8) for _, g in x.groupby('company')])
            for v, y in (('all from 2023', x), ('outside 2020-23 (2024 on)', out(x)), ('last 8 per company', L8)):
                s = score(y, f, hard); rows.append(dict(form=f, company=co, view=v, **s))
                print(f"{f:8} {co:7} {v:28} {s['wins']}/{s['of']}; miss {s['miss']}% v {s['hard_miss']}%; no lead {s['no_lead']}")
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
