"""Independent review, 28 December 2026. Own code: reads the saved raw Elexon files (data/) and reported_cum.csv; score.py is not imported.
ADDED RIVALS, listed and committed before any of them was scored. All use only British gas output from Elexon (all plants together) and
RWE figures in print on the forecast date. They may lower the word, never raise it. For half-years n quarters means n/2 half-years, rounded up.
  s_same       national output x mean share of the same season in every earlier year in print
  s_last_step  national x last share x mean past step of the share from the previous season to this one
  s_avg4_step  national x share of the last four x mean past (share of this season / share of the four before it)
  s_avg2, s_avg3, s_avg6   national x share over the last 2, 3, 6 quarters
  s_ya_avg4    half national x share a year ago, half national x share of the last four
  s_last_avg4  half national x last share, half national x share of the last four
  s_three      a third each: last share, share a year ago, share of the last four
  s_line8      straight line of RWE's output on national output over the last eight quarters
  s_log        the same line in logarithms over all earlier periods
Where one cannot be worked out it takes national x last share (harder than the draft's stand-in, the year-ago figure).
Not scored, inputs not saved and too many requests: plants' availability notices, power and gas prices (spark spread)."""
import glob, json, math, os, sys
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data')
OLD13 = ['T_PEMB-11', 'T_PEMB-21', 'T_PEMB-31', 'T_PEMB-41', 'T_PEMB-51', 'T_STAY-1', 'T_STAY-2', 'T_STAY-3', 'T_STAY-4', 'T_DIDCB5', 'T_DIDCB6', 'T_LBAR-1', 'E_GYAR-1']
KL = 'E_KLYN-A-1'
load = lambda p: json.load(open(p, encoding='utf-8'))
mon = lambda y, m: f'{y}-{m:02d}'

def raw_inputs():
    met, spikes, runs = {}, [], {}
    for p in sorted(glob.glob(D + '/b1610/*.json')):
        k = os.path.basename(p)[:7]; seen = set()
        for r in load(p):
            i = (r['bmUnit'], r['settlementDate'], r['settlementPeriod'])
            if r['settlementDate'][:7] != k or i in seen: continue
            seen.add(i); met[k, i[0]] = met.get((k, i[0]), 0) + max(r['quantity'], 0) / 1000
            runs.setdefault(k, {}); runs[k][r['settlementRunType']] = runs[k].get(r['settlementRunType'], 0) + 1
            if 'PEMB' in i[0] and r['quantity'] > 240: spikes.append((i[1], i[2], i[0], r['quantity'] * 2, r['settlementRunType']))
    plan, hours = {}, {}
    seen = set()
    for p in sorted(glob.glob(D + '/pn/*.json')):
        d = pd.DataFrame(load(p))
        if d.empty: continue
        d = d.drop_duplicates(['bmUnit', 'timeFrom', 'timeTo']); a = pd.to_datetime(d.timeFrom, utc=True); b = pd.to_datetime(d.timeTo, utc=True)
        h = (b - a).dt.total_seconds() / 3600; e = (d.levelFrom.clip(lower=0) + d.levelTo.clip(lower=0)) / 2 * h / 1000
        k = a.dt.tz_convert('Europe/London').dt.strftime('%Y-%m')
        for u, f, t, m, x, y in zip(d.bmUnit, d.timeFrom, d.timeTo, k, e, h):
            if (u, f, t) in seen: continue
            seen.add((u, f, t)); plan[m, u] = plan.get((m, u), 0) + x; hours[m, u] = hours.get((m, u), 0) + y
    nat = {}
    for p in sorted(glob.glob(D + '/fuelhh/*.json')):
        k = os.path.basename(p)[:7]; last = {}
        for r in load(p):
            i = (r['settlementDate'], r['settlementPeriod'])
            if i[0][:7] == k and (i not in last or r['publishTime'] > last[i][0]): last[i] = (r['publishTime'], r['generation'])
        if last: nat[k] = sum(v[1] for v in last.values()) / 2000
    return met, plan, hours, nat, spikes, runs

def printed():
    T = {(r.year, r.span): r.gwh for r in pd.read_csv(H + '/reported_cum.csv').itertuples()}
    Q, S = {}, {}
    for y in range(2015, 2027):
        c = [0] + [T.get((y, s)) for s in ('Q1', 'H1', '9M', 'FY')]
        for i in range(4):
            if c[i] is not None and c[i + 1] is not None: Q[y * 4 + i] = c[i + 1] - c[i]
        if y <= 2019 and c[2] and c[4]: S[y * 2], S[y * 2 + 1] = c[2], c[4] - c[2]
    return Q, S

def label(t, per): return f'{t // 4}Q{t % 4 + 1}' if per == 4 else f'{t // 2}H{t % 2 + 1}'
def total(M, per):
    out = {}; n = 12 // per
    for t in range(2016 * per, 2027 * per):
        ms = [mon(t // per, (t % per) * n + j + 1) for j in range(n)]
        if all(m in M for m in ms): out[t] = sum(M[m] for m in ms)
    return out

def rows(A, X, N, per, minmain):
    out = []
    for t in sorted(A):
        if t not in X or t - per not in A: continue
        P = {k: v for k, v in A.items() if k < t}; n = lambda q: q if per == 4 else math.ceil(q / 2)
        g = lambda i: P.get(t - i, math.nan); sh = {k: P[k] / N[k] for k in P if k in N}; nt = N[t]
        def share(q, Z=N):
            k = [t - i for i in range(1, n(q) + 1)]; return sum(P[j] for j in k) / sum(Z[j] for j in k) if all(j in P and j in Z for j in k) else math.nan
        ks = [t - i for i in range(1, per + 1) if t - i in P and t - i in X]
        if len(ks) < minmain: continue
        f = {'main': X[t] * sum(P[k] for k in ks) / sum(X[k] for k in ks), 'raw': X[t]}
        av = lambda q: sum(g(i) for i in range(1, n(q) + 1)) / n(q)
        ya, la = g(per), g(1); same = [k for k in P if k % per == t % per]
        st = [P[k] / P[k - 1] for k in same if k - 1 in P]
        s4 = [P[k] * per / sum(P[k - i] for i in range(1, per + 1)) for k in same if all(k - i in P for i in range(1, per + 1))]
        o = {'ya': ya, 'last': la, 'mean_ya_last': (ya + la) / 2, 'ya2': (ya + g(2 * per)) / 2, 'ya_growth': ya * la / g(per + 1),
             'last_season': la * np.mean(st) if st else math.nan, 'avg4_season': av(4) * np.mean(s4) if s4 else math.nan}
        for q in (3, 4, 6, 8): o[f'avg{q}'] = av(q); o[f'ya_avg{q}'] = (ya + av(q)) / 2
        o['nat_ya'], o['nat_last'] = nt * sh.get(t - per, math.nan), nt * sh.get(t - 1, math.nan); o['nat_avg4'], o['nat_avg8'] = nt * share(4), nt * share(8)
        o['nat_ya2'] = nt * (sh.get(t - per, math.nan) + sh.get(t - 2 * per, math.nan)) / 2; o['nat_mix'] = (o['nat_ya'] + o['nat_last']) / 2
        for z in ('ya', 'last', 'avg4'): o[f'nat_{z}_half'] = (o[f'nat_{z}'] + ya) / 2
        kk = sorted(sh); line = lambda ks, F=lambda v: v: np.polyval(np.polyfit([F(N[k]) for k in ks], [F(P[k]) for k in ks], 1), F(nt))
        enough = len(kk) >= (6 if per == 4 else 4); o['nat_line'] = line(kk) if enough else math.nan
        fb = [k for k, v in o.items() if v != v]; o = {k: ya if v != v else v for k, v in o.items()}
        ss = [k for k in same if k in sh]; s1 = [sh[k] / sh[k - 1] for k in ss if k - 1 in sh]
        s5 = [sh[k] / (sum(P[k - i] for i in range(1, per + 1)) / sum(N[k - i] for i in range(1, per + 1))) for k in ss if all(k - i in sh for i in range(1, per + 1))]
        l8 = [k for k in kk if k >= t - n(8)]
        w = {'s_same': nt * np.mean([sh[k] for k in ss]) if ss else math.nan, 's_last_step': o['nat_last'] * np.mean(s1) if s1 else math.nan,
             's_avg4_step': nt * share(4) * np.mean(s5) if s5 else math.nan, 's_avg2': nt * share(2), 's_avg3': nt * share(3), 's_avg6': nt * share(6)}
        w['s_ya_avg4'] = nt * (sh.get(t - per, math.nan) + share(4)) / 2; w['s_last_avg4'] = nt * (sh.get(t - 1, math.nan) + share(4)) / 2
        w['s_three'] = nt * (sh.get(t - 1, math.nan) + sh.get(t - per, math.nan) + share(4)) / 3
        w['s_line8'] = line(l8) if len(l8) == n(8) else math.nan; w['s_log'] = math.exp(line(kk, math.log)) if enough else math.nan
        fb += [k for k, v in w.items() if v != v]; w = {k: o['nat_last'] if v != v else v for k, v in w.items()}
        out.append(dict(period=label(t, per), per=per, year=t // per, actual=A[t], count=X[t], nat=nt, standins=' '.join(fb), **f, **o, **w))
    return out

def score(d, names, kind, who='main'):
    b = d.actual if kind == 1 else d.groupby('per').actual.transform('mean')
    e = {n: (d[n] - d.actual).abs() / b * 100 for n in names + [who]}; h = min(names, key=lambda n: e[n].mean()); w = e[who] < e[h]
    n, k, l8, a, r = len(d), int(w.sum()), int(w.tail(8).sum()), e[who].mean(), e[h].mean()
    v = 'too few' if n < 12 else 'worth building' if k >= .7 * n and l8 >= 5 and a < r else 'caution' if a <= .9 * r and 2 * k >= n else 'skip'
    flip = 'too few' if n < 12 else 'worth building' if k - 1 >= .7 * n and l8 - 1 >= 5 and a < r else 'caution' if a <= .9 * r and 2 * (k - 1) >= n else 'skip'
    if v == 'worth building' and flip != v: v = 'caution (numbers pass, one flipped win fails)'
    return dict(won=f'{k} of {n}', last8=l8, miss=round(a, 2), rival=h, rival_miss=round(r, 2), word=v)

if __name__ == '__main__':
    met, plan, hours, nat, spikes, runs = raw_inputs(); Q, S = printed()
    units = lambda m: OLD13 + ([KL] if m >= '2020-03' else [])
    M = {m: sum(met.get((m, u), 0) for u in units(m)) for m in {k[0] for k in met}}; P = {m: sum(plan.get((m, u), 0) for u in OLD13) for m in {k[0] for k in plan}}
    five = [mon(2019, i) for i in range(2, 7)]; k = sum(M[m] for m in five) / sum(P[m] for m in five)
    full = {m: min(hours.get((m, u), 0) for u in OLD13) / (pd.Period(m).days_in_month * 24) for m in P}
    X = {m: P[m] * k for m in P if m < '2019-02' and m >= '2016-03'}; X.update({m: v for m, v in M.items() if m >= '2019-02'})
    Fill = {m: v / full[m] if m < '2019-02' else v for m, v in X.items()}
    bad = {m for m in full if m < '2019-02' and full[m] < .9}
    print('factor metered/planned', round(k, 4), '| planned months under 90% complete', sorted(m for m in bad if m >= '2016-03'))
    def table(X, drop_bad=True):
        a = pd.DataFrame(rows(S, total(X, 2), total(nat, 2), 2, 1)); a = a[a.year >= 2017]
        if drop_bad: a = a[~a.period.isin(['2019H1'])]
        return pd.concat([a, pd.DataFrame(rows(Q, total(X, 4), total(nat, 4), 4, 4))], ignore_index=True)
    d = table(X); c = d[~d.year.between(2020, 2023)].reset_index(drop=True)
    cols = list(d.columns); A = cols[cols.index('ya'):cols.index('nat_line') + 1]; W = cols[cols.index('s_same'):]
    mine = pd.read_csv(H + '/periods.csv').set_index('period'); z = c.set_index('period')
    print('periods', len(c), 'rivals', len(A), '+', len(W), '| largest difference to periods.csv, GWh:', round(max((z[n] - mine.loc[z.index, n]).abs().max() for n in A + ['main', 'raw']), 3))
    print(c[['period', 'actual', 'count', 'main', 'raw', 'nat_last', 'nat_ya', 'nat_avg4', 'standins']].round(0).to_string(index=False))
    conf = ['2024Q2', '2024Q3', '2024Q4', '2025Q1', '2025Q2', '2025Q3', '2025Q4', '2026Q1']
    views = {'all 16': c, '11 quarters': c[c.per == 4], '5 half-years': c[c.per == 2], 'last 8': c.tail(8), 'sheet date confirmed (8)': c[c.period.isin(conf)],
             'before October 2025': c[~c.period.isin(['2025Q4', '2026Q1', '2026Q2', '2026Q3'])], 'since October 2025': c.tail(4), '2020-23, not counted': d[d.year.between(2021, 2023)]}
    for t, names in (('1. DRAFT RIVALS', A), ('2. DRAFT AND ADDED RIVALS', A + W)):
        print('\n' + t)
        for v, x in views.items():
            for m in (1, 2): print(f'  {v:26} measure {m}', score(x, names, m))
    for m in (1, 2):
        b = c.actual if m == 1 else c.groupby('per').actual.transform('mean'); e = {n: round(((c[n] - c.actual).abs() / b * 100).mean(), 2) for n in A + W + ['main', 'raw']}
        print(f'\nmisses, measure {m}, best 12:', dict(sorted(e.items(), key=lambda kv: kv[1])[:12]), '| added:', {n: e[n] for n in W})
    print('\n3. BARE COUNT in place of the formula');
    for m in (1, 2):
        for v in ('all 16', 'last 8', 'since October 2025'): print(f'  {v:20} measure {m}', score(views[v], A + W, m, 'raw'))
    print('\n4. EACH PERIOD LEFT OUT (all rivals), words other than the full set:')
    for m in (1, 2):
        w0 = score(c, A + W, m)
        for i in c.index:
            s = score(c.drop(i), A + W, m)
            if s['word'] != w0['word']: print('  measure', m, 'without', c.period[i], s)
    f = table(Fill, False); f = f[~f.year.between(2020, 2023)]
    print('\n5. MISSING PLANNED DAYS FILLED (after the score, cannot raise the word)'); [print('  measure', m, score(f, A + W, m)) for m in (1, 2)]
    print('\n6. DRIFT: printed less counted, GWh, and GWh by plant'); QX = {}
    plants = {'Pembroke': OLD13[:5], 'Staythorpe': OLD13[5:9], 'Didcot': OLD13[9:11], 'Barford': ['T_LBAR-1'], 'Yarmouth': ['E_GYAR-1'], 'Lynn': [KL]}
    tab = []
    for t in range(2021 * 4, 2026 * 4 + 3):
        ms = [mon(t // 4, t % 4 * 3 + j) for j in (1, 2, 3)]; r = {p: sum(met.get((m, u), 0) for m in ms for u in us) for p, us in plants.items()}
        n = sum(nat[m] for m in ms); x = sum(r.values()); tab.append(dict(q=label(t, 4), printed=Q[t], counted=x, gap=Q[t] - x, ratio=Q[t] / x, national=n, share_printed=Q[t] / n, share_counted=x / n, **r))
    print(pd.DataFrame(tab).round(3).to_string(index=False))
    print('Settlement runs since September 2025:', {m: r for m, r in runs.items() if m >= '2025-09'})
    print('\n7. Pembroke half-hours above 480 MW (a unit makes about 450):', len(spikes)); s = pd.DataFrame(spikes, columns=['date', 'period', 'unit', 'MW', 'run'])
    print(s.groupby([s.date.str[:7], 'run']).agg(n=('MW', 'size'), highest=('MW', 'max'), excess_GWh=('MW', lambda v: ((v - 450) / 2000).sum())).round(2).to_string())
    # added after the run above: whole months of planned against metered output in the first odd quarter (two requests to Elexon, saved in data/review_pn)
    if 'plan' in sys.argv:
        sys.path.insert(0, H); import net, pathlib
        for a, b in (('2025-10-01', '2025-11-01'), ('2025-12-01', '2026-01-01')):
            s, _, _ = net.fetch('https://data.elexon.co.uk/bmrs/api/v1/datasets/PN/stream?from=%sT00:00Z&to=%sT00:00Z&%s' % (a, b, '&'.join('bmUnit=' + u for u in OLD13 + [KL])), pathlib.Path(D) / 'review_pn' / (a[:7] + '.json'))
            if s != 200: sys.exit(f'stopped at {s}')
    print('\n8. Planned against metered output, whole months (GWh)')
    for p in sorted(glob.glob(D + '/review_pn/*.json')):
        k = os.path.basename(p)[:7]; q = pd.DataFrame(load(p)).drop_duplicates(['bmUnit', 'timeFrom', 'timeTo']); a, b = pd.to_datetime(q.timeFrom, utc=True), pd.to_datetime(q.timeTo, utc=True)
        q['e'] = (q.levelFrom.clip(lower=0) + q.levelTo.clip(lower=0)) / 2 * (b - a).dt.total_seconds() / 3.6e6; q['h'] = (b - a).dt.total_seconds() / 3600
        ok = a.dt.strftime('%Y-%m') == k; g = q[ok].groupby('bmUnit')[['e', 'h']].sum(); x = pd.Series({u: met[k, u] for u in g.index})
        print(' ', k, 'planned', round(g.e.sum(), 1), 'metered', round(x.sum(), 1), 'ratio', round(x.sum() / g.e.sum(), 3), 'fewest hours of plan', round(g.h.min()), {u: (round(g.e[u]), round(x[u])) for u in g.index})
    print('\n9. Tonnes of carbon per printed and per counted GWh (annual report 2025, page 43: 6.8 and 7.5 million tonnes, all British plants)')
    cy = {y: sum(M[mon(y, i)] for i in range(1, 13)) for y in (2024, 2025)}; pr = {2024: 18662, 2025: 20034}
    for n, v in (('printed', pr), ('counted', cy)):
        print(' ', n, {y: round(v[y]) for y in v}, 'tonnes per GWh', {y: round(t * 1e6 / v[y], 1) for y, t in ((2024, 6.8), (2025, 7.5))}, 'change %', [round((t2 / v[2025]) / (t1 / v[2024]) * 100 - 100, 1) for t1, t2 in ((6.85, 7.45), (6.8, 7.5), (6.75, 7.55))], '(lowest, middle, highest with rounding)')
    print('\n10. Formula against bare count, only periods whose count is all metered (before 2019 the bare count needs a factor known only in mid-2019)')
    for t, x in (('11 quarters', c[c.per == 4]), ('11 quarters + 2019H2', c[(c.per == 4) | (c.period == '2019H2')])):
        for m in (1, 2):
            print(f'  {t:22} measure {m} formula', score(x, A + W, m), '| bare count', score(x, A + W, m, 'raw')['miss'], score(x, A + W, m, 'raw')['won'])
    days = sorted({r['settlementDate'] for r in load(sorted(glob.glob(D + '/b1610/*.json'))[-1])}); print('Newest metered day in the file fetched on 28 December 2026:', days[-1])
