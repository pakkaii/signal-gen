"""Scores the forecast fixed in frozen_choices.json: JSW Energy's quarterly net generation (thermal + hydro, million units, MU).
Inputs: stations_april_to_date.csv (stations.py), extra_dates.json (readings on the day before a mid-quarter purchase),
file_dates.csv (when each quarter-end file was last changed), capacity.csv (public dates), data/revenue.csv (reported figures;
kept local because the company's site allows copying for personal use only). Only percent misses are printed.
Quarters are calendar quarters. A miss is a percent of the reported figure."""
import json, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
P = lambda s: pd.Period(s, 'Q')
THERMAL = ['Torangallu I', 'Torangallu II', 'Ratnagiri', 'Barmer', 'Utkal', 'Mahanadi', 'Bandakhar']; HYDRO = ['Karcham', 'Baspa', 'Kutehr', 'Tidong']
OLD = ['Torangallu I', 'Torangallu II', 'Ratnagiri', 'Barmer', 'Karcham', 'Baspa']
PLANT = {'Torangallu I': 'vijayanagar', 'Torangallu II': 'vijayanagar', 'Ratnagiri': 'ratnagiri', 'Barmer': 'barmer', 'Utkal': 'utkal', 'Mahanadi': 'mahanadi', 'Bandakhar': 'bandakhar'}


def signal():
    d = pd.read_csv(H/'stations_april_to_date.csv'); d['q'] = pd.PeriodIndex(d.quarter_end, freq='Q')
    cum = d.pivot(index='q', columns='station', values='april_to_date_mu').fillna(0.0); entry = json.loads((H/'extra_dates.json').read_text()); out = {}
    for q in cum.index:
        row = {}
        for st in cum.columns:
            e = entry.get(st)                                       # {"first_day": , "april_to_date_day_before": }; none for plants owned throughout
            if e and q < P(e['first_day']): continue
            if e and q == P(e['first_day']): base = e['april_to_date_day_before']
            elif q.quarter == 2: base = 0.0
            elif q-1 in cum.index: base = cum.at[q-1, st]
            else: row = None; break
            row[st] = cum.at[q, st]-base
        if row is not None: out[q] = row
    s = pd.DataFrame(out).T.sort_index()
    s['T'] = s[[c for c in THERMAL if c in s]].sum(axis=1); s['Hy'] = s[[c for c in HYDRO if c in s]].sum(axis=1); s['S'] = s['T']+s['Hy']
    return s


def mwdays():
    """Average owned and running capacity x hours of the quarter = most the plants could make (MU), by class and plant."""
    c = pd.read_csv(H/'capacity.csv', parse_dates=['from_date']); out = {}
    for q in pd.period_range('2015Q1', '2026Q4', freq='Q'):
        a, b = q.start_time.normalize(), q.end_time.normalize(); r = {}
        for _, x in c.iterrows():
            days = max(0, (b-max(a, x.from_date)).days+1); v = x.mw*days*24/1000
            r[x['class']] = r.get(x['class'], 0)+v; r[x.plant] = r.get(x.plant, 0)+v
        out[q] = r
    m = pd.DataFrame(out).T.fillna(0.0); m['A'] = m['T']+m['Hy']; return m


def rivals(q, A, C):
    """Every no-signal forecast for quarter q from series A (only quarters before q are read) and capacity C (known in advance)."""
    g = lambda s, k: s.get(k, np.nan); nz = np.nan
    f = {}
    L = {k: A[k]/C[k] for k in A if C.get(k, 0) > 0}
    def forms(X, u, tag):                                           # X is A itself (u = 1) or the load L (u = this quarter's capacity)
        last, ya = g(X, q-1), g(X, q-4); r = {}
        r['last'] = last; r['yearago'] = ya; r['yearago_growth'] = ya*last/g(X, q-5); r['half'] = (last+ya)/2
        r['avg2y'] = (ya+g(X, q-8))/2
        steps = [g(X, q-4*k)/g(X, q-4*k-1) for k in (1, 2, 3)]; steps = [x for x in steps if not np.isnan(x)]
        r['last_season'] = last*np.mean(steps) if steps else nz
        for n in (3, 4, 6):
            w = np.mean([g(X, q-i) for i in range(1, n+1)]); r[f'avg{n}'] = w
            sh = [g(X, q-4*k)/np.mean([g(X, q-4*k-i) for i in range(1, n+1)]) for k in (1, 2, 3)]; sh = [x for x in sh if not np.isnan(x)]
            r[f'avg{n}_season'] = w*np.mean(sh) if sh else nz
        r['half_ya_lastseason'] = (ya+r['last_season'])/2
        return {k+tag: v*u for k, v in r.items()}
    f.update(forms(A, 1.0, '')); f.update(forms(L, C.get(q, np.nan), '_cap'))
    return f


def build():
    r = pd.read_csv(H/'data/revenue.csv'); r['q'] = pd.PeriodIndex(r.quarter, freq='Q'); r = r.set_index('q').sort_index()
    s = signal(); C = mwdays(); fd = pd.read_csv(H/'file_dates.csv', parse_dates=['last_changed']).set_index('quarter')
    r['T'] = r.thermal; r['Hy'] = r.hydro; r['A'] = r['T']+r['Hy']; out = []
    for q in r.index:
        if pd.isna(r.release_date[q]): continue                     # comparatives only: history, never forecast
        cut = pd.Timestamp(r.release_date[q])-pd.Timedelta(days=5)
        known = [k for k in r.index if k < q and pd.Timestamp(r.in_print[k]) <= cut]
        X = {c: {k: r.at[k, c] for k in known if not pd.isna(r.at[k, c])} for c in ('A', 'T', 'Hy')}
        cc = {c: C[c].to_dict() for c in ('A', 'T', 'Hy')}
        row = dict(quarter=str(q), release=r.release_date[q], actual=r.A[q], thermal=r['T'][q], hydro=r.Hy[q])
        on_time = str(q) in fd.index and fd.last_changed[str(q)] <= cut; both = [k for k in known if k in s.index and k in X['A']]
        L = max(both) if both else None
        if on_time and q in s.index and L is not None:
            row.update(signal=s.S[q], ratio_from=str(L), lead_days=(pd.Timestamp(r.release_date[q])-fd.last_changed[str(q)].normalize()).days)
            row['MAIN'] = s.S[q]*X['A'][L]/s.S[L]
            row['V_class'] = s['T'][q]*X['T'][L]/s['T'][L]+s.Hy[q]*X['Hy'][L]/s.Hy[L]
            if q >= P('2021Q4') and L >= P('2021Q4') and not pd.isna(r.ratnagiri[L]):
                row['V_ratnagiri_held'] = r.ratnagiri[L]+(s['T'][q]-s.Ratnagiri[q])*(X['T'][L]-r.ratnagiri[L])/(s['T'][L]-s.Ratnagiri[L])+s.Hy[q]*X['Hy'][L]/s.Hy[L]
            else: row['V_ratnagiri_held'] = row['V_class']
            if q-4 in s.index and q-4 in X['A']: row['B_yearago_ratio'] = s.S[q]*X['A'][q-4]/s.S[q-4]
            row['B_raw_sum'] = s.S[q]
            l4 = [k for k in both if k >= q-4]; row['B_avg4_ratio'] = s.S[q]*np.mean([X['A'][k]/s.S[k] for k in l4]) if l4 else np.nan
        R = rivals(q, X['A'], cc['A']); RT = rivals(q, X['T'], cc['T']); RH = rivals(q, X['Hy'], cc['Hy'])
        for k, v in R.items(): row['R_'+k] = v
        for k in RT: row['R_class_'+k] = RT[k]+RH[k]                 # the same form on thermal and hydro separately
        # the sensible mixtures: thermal follows recent levels, hydro follows the season
        plant = 0.0
        for p in ('vijayanagar', 'ratnagiri', 'barmer', 'utkal', 'mahanadi', 'bandakhar'):
            if p not in C: continue
            cq, cl = C.at[q, p], C.at[q-1, p]
            if cq == 0: continue
            v = r.at[q-1, p] if q-1 in known and p in r else np.nan
            plant += v/cl*cq if cl > 0 and not pd.isna(v) else (X['T'].get(q-1, np.nan)/C.at[q-1, 'T'])*cq     # no history of its own: the fleet's load
        TH = {'plant_last': plant, **{k: RT[k] for k in ('last_cap', 'half_cap', 'yearago_cap', 'avg3_cap', 'avg4_cap', 'avg6_cap', 'last', 'avg4')}}
        for a, v in TH.items():
            for b in ('yearago_cap', 'avg2y_cap', 'last_season_cap'): row[f'R_mix_{a}+{b}'] = v+RH[b]
        out.append(row)
    return pd.DataFrame(out)


def grade(d, f, cols, floor=0.8):
    d = d.dropna(subset=[f]); pm = lambda c: (d[c]-d.actual).abs()/d.actual*100; e = pm(f); res = {}
    for c in cols:
        k = d[c].notna()
        if k.sum() >= floor*len(d): res[c] = (int((e[k] < pm(c)[k]).sum()), int(k.sum()), float(pm(c)[k].mean()), float(e[k].mean()))
    return res, float(e.mean()), len(d)


def verdict(w, n, w8, miss, rmiss):
    if n < 12: return 'too few'
    if w/n >= .7 and w8 >= 5 and miss < rmiss: return 'worth building'
    return 'build with caution' if miss <= .9*rmiss and w/n >= .5 else 'skip'


if __name__ == '__main__':
    d = build(); d.to_csv(H/'data/quarters.csv', index=False, float_format='%.6g')
    pd.set_option('display.width', 250)
    R = [c for c in d if c.startswith('R_')]; B = [c for c in d if c.startswith('B_')]; F = d.dropna(subset=['MAIN'])
    out = F[~F.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]; l8 = out.tail(8)
    res, m, n = grade(out, 'MAIN', R); hard = min(res, key=lambda c: res[c][2])
    t = F[['quarter', 'release', 'lead_days', 'ratio_from']].copy(); print('Misses in percent of the reported figure (forecast less reported):')
    for c in ('MAIN', 'V_class', 'V_ratnagiri_held', 'B_yearago_ratio', hard): t[c] = ((F[c]/F.actual-1)*100).round(1)
    print(t.to_string(index=False)); t.to_csv(H/'misses.csv', index=False)
    rows = []
    def show(form, name, x, cols, h):
        r, m, n = grade(x, form, cols, 0.0)
        rows.append(dict(form=form, view=name, wins=r[h][0], of=r[h][1], miss=round(r[h][3], 2), rival=h, rival_miss=round(r[h][2], 2)))
        print(f'{form:17} {name:28} {r[h][0]}/{r[h][1]}  miss {r[h][3]:.2f}% v {r[h][2]:.2f}% ({h})')
    print(f'\nGRADE A. Hardest no-signal forecast on the {n} counted quarters: {hard}')
    for form in ('MAIN', 'V_class', 'V_ratnagiri_held', 'B_yearago_ratio'):
        for name, x in {'counted (outside 2020-23)': out, 'last 8': l8, 'all': F, 'first 6 (2018-19)': out[out.quarter < '2020'], 'without 2025Q1, 2025Q2': out[~out.quarter.isin(['2025Q1', '2025Q2'])]}.items():
            if len(x.dropna(subset=[form])): show(form, name, x, R, hard)
        r8 = grade(l8, form, R)[0]; h8 = min(r8, key=lambda c: r8[c][2]); print(f'   hardest on the last 8 alone: {h8} {r8[h8][0]}/{r8[h8][1]} miss {r8[h8][2]:.2f}%')
    a, b = grade(out, 'MAIN', R)[0][hard], grade(l8, 'MAIN', R)[0][hard]
    print('VERDICT (grade A, main):', verdict(a[0], a[1], b[0], a[3], a[2]), '| with one win flipped:', verdict(a[0]-1, a[1], b[0]-1, a[3], a[2]))
    print('  main against each of the ten hardest:', [(k, v[0], v[1], round(v[2], 2)) for k, v in sorted(res.items(), key=lambda t: t[1][2])[:10]])
    rb = grade(out, 'MAIN', B)[0]; hb = min(rb, key=lambda c: rb[c][2]); print('GRADE B (shorter forms using the station file):', {k: (v[0], v[1], round(v[2], 2)) for k, v in rb.items()})
    b8 = grade(l8, 'MAIN', B)[0][hb]; print('  verdict B:', verdict(rb[hb][0], rb[hb][1], b8[0], rb[hb][3], rb[hb][2]), hb)
    print('Leave one quarter out (wins/of, our miss, rival miss):')
    for q in out.quarter:
        x = grade(out[out.quarter != q], 'MAIN', R)[0]; h = min(x, key=lambda c: x[c][2]); print('  ', q, x[h][0], '/', x[h][1], f'{x[h][3]:.2f} v {x[h][2]:.2f}', h)
    pd.DataFrame(rows).to_csv(H/'scores.csv', index=False)
