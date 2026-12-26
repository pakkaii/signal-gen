"""Older tests: each fixed main formula against the hardest forecast that does not use the signal. Rules: lists/older_tests.md, committed before this ran.
Reads the studies' own saved inputs; writes nothing into them. Prints averages and counts only (some inputs are private).   python older_tests.py > out_older_tests.txt"""
import contextlib, importlib.util, io, os, pathlib, statistics as st, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); ST = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; nan = float('nan')

def load(folder, file='score.py', stop=None):
    """a study's scorer as a dictionary of its names; with stop, only the lines before the first one that starts with stop (so nothing is written)"""
    d = ST / folder; os.chdir(d)
    for m in ('score', 'cal', 'net', 'prices', 'signal_lng', 'checks'): sys.modules.pop(m, None)
    sys.path[:] = [p for p in sys.path if not p.startswith(str(ST) + os.sep)]; sys.path.insert(0, str(d))
    src = (d / file).read_text(encoding='utf-8')
    if stop: src = src[:src.index('\n' + stop) + 1]
    g = {'__file__': str(d / file), '__name__': 'study'}
    class Out(io.StringIO):
        def reconfigure(self, **k): pass
    with contextlib.redirect_stdout(Out()): exec(compile(src, file, 'exec'), g)
    return g

def qback(p, n=1): i = int(p[:4]) * 4 + int(p[5]) - 1 - n; return f'{i // 4}Q{i % 4 + 1}'
def season(val, p, back, year, mult=True):
    """last period x (or +) the average change between the same two periods in up to three earlier years"""
    c = []
    for y in (1, 2, 3):
        a, b = val(back(p, y * year)), val(back(p, y * year + 1))
        if a is not None and b is not None and a == a and b == b: c.append(a / b if mult else a - b)
    l = val(back(p, 1)); return None if not c or l is None else l * st.mean(c) if mult else l + st.mean(c)

def word(w, n, w8, a, b, flip=False):
    if n < 12: return 'too few'
    k = 1 if flip else 0
    if w - k >= .7 * n and w8 - k >= 5 and a < b: return 'WORTH BUILDING'
    return 'CAUTION' if a <= .9 * b and w >= .5 * n else 'SKIP'
class T:
    """misses per counted period, in order"""
    def __init__(s, name, unit='%'): s.name, s.unit, s.P, s.M, s.nolead = name, unit, [], {}, set()
    def add(s, p, main, **riv):
        i = len(s.P); s.P.append(p)
        for k, v in {'MAIN': main, **riv}.items(): s.M.setdefault(k, [None] * i).append(None if v is None or v != v else float(v))
        for k in s.M:
            if len(s.M[k]) <= i: s.M[k].append(None)
    def rec(s, r, idx=None):
        idx = [i for i in (idx if idx is not None else range(len(s.P))) if s.M[r][i] is not None]; m, o = s.M['MAIN'], s.M[r]
        won = [m[i] < o[i] and s.P[i] not in s.nolead for i in idx]; a, b = st.mean(m[i] for i in idx), st.mean(o[i] for i in idx)
        return sum(won), len(idx), sum(won[-8:]), a, b, st.mean(m[i] for i in idx[-8:]), st.mean(o[i] for i in idx[-8:])
    def show(s, r):
        w, n, w8, a, b, a8, b8 = s.rec(r); g, h = word(w, n, w8, a, b), word(w, n, w8, a, b, True)
        return f'{w:>3}/{n:<3} {a:7.3f} v {b:7.3f}{s.unit}   last 8: {w8}/{min(8, n)} {a8:7.3f} v {b8:7.3f}   {g}' + ('' if g == h else f' (one flipped period fails it: held at CAUTION)')
    def report(s, rec, groups):
        print(f'\n######## {s.name}: {len(s.P)} counted, {s.P[0]} to {s.P[-1]}\nrecorded score, reproduced against "{rec}":\n   {s.show(rec)}')
        for g, names in groups.items():
            names = [n for n in names if n in s.M]; print(f'-- {g}')
            for n in sorted(names, key=lambda n: s.rec(n)[4] / s.rec(n)[3]): print(f'   {n:58s}{s.show(n)}')
            full = [n for n in names if s.rec(n)[1] == len(s.P)]; h = min(full, key=lambda n: s.rec(n)[4]); part = [n for n in names if 12 <= s.rec(n)[1] < len(s.P)]
            print(f'   => hardest: {h}: {s.show(h)}' + ''.join(f'\n      on part of the periods: {n}: {s.show(n)}' for n in part))
            c = {}
            for i in range(len(s.P)):
                idx = [j for j in range(len(s.P)) if j != i]; hh = min(full, key=lambda n: s.rec(n, idx)[4]); x = s.rec(hh, idx); k = word(*x[:5]); c.setdefault(k, []).append(s.P[i])
            print('      leaving out one period, hardest chosen again:', {k: len(v) for k, v in c.items()})

# ------------------------------------------------------------------ Porsche SE
g = load('c_porsche_se'); F, A, e, SH = g['F'], g['A'], g['e'], g['share']; t = T('Porsche SE, profit share from Volkswagen (miss scaled by the last four quarters)'); val = A.get
t.nolead = {p for p in g['counted'] if F[p]['lead'] <= 0}
for p in g['counted']:
    f, y = dict(F[p]['f']), F[p]['y']; l = [val(qback(p, i)) for i in (1, 2, 3, 4)]
    f |= {'average of last four': st.mean(l), 'half last, half year ago': (l[0] + l[3]) / 2, 'last quarter x change in share owned': l[0] * SH(F[p]['fd']) / SH(g['VREL'][qback(p, 1)]), 'last quarter + usual change of season': season(val, p, qback, 4, False)}
    main = f.pop('MAIN'); t.add(p, abs(main - A[p]) / y * 100, **{k: None if v is None else abs(v - A[p]) / y * 100 for k, v in f.items() if k not in ('S1', 'S2', 'COMBINED')})
t.report('share_only_goodwill', {'without the signal': ['last_quarter', 'year_ago', 'year_ago_x_growth', 'avg_two_years', 'guidance', 'average of last four', 'half last, half year ago', 'last quarter x change in share owned', 'last quarter + usual change of season']})

# ------------------------------------------------------------------ Legend
g = load('c_legend', stop='P.to_csv'); P = g['P'][~g['P'].excluded]; t = T('Legend Holdings, half-year revenue'); q0, D, yuan, fxh, K = g['qs'], g['D'], g['yuan'], g['fxh'], g['K']
act = {r.half: r.actual for r in g['P'].itertuples()}; hb = lambda h, n=1: f'{(2 * int(h[:4]) + int(h[5]) - 1 - n) // 2}H{(2 * int(h[:4]) + int(h[5]) - 1 - n) % 2 + 1}'
for r in P.itertuples():
    y = int(r.half[:4]) + (.5 if r.half[5] == '2' else 0.)
    if 2020 <= y < 2024: continue
    a, l = y - 1, y - .5; q = q0(y)[0]; f = {k: getattr(r, k) for k in g['S']}; dol = K.revenue_usd_m[q] / K.revenue_usd_m[g['back'](q)]
    f['earlier Lenovo quarter in dollars x rate of the whole half'] = r.S_yearago * dol * fxh(y) / fxh(a)
    if y >= 2015.5: f['year ago x latest growth, rate corrected'] = r.S_growth * (fxh(y) / fxh(a)) / (fxh(l) / fxh(l - 1))
    s = season(act.get, r.half, hb, 2); f['last half x usual season'] = s; f['last half x usual season x rate'] = s and s * fxh(y) / fxh(l)
    t.add(r.half, abs(r.form / r.actual - 1) * 100, **{k: None if v is None else abs(v / r.actual - 1) * 100 for k, v in f.items()})
no = ['S_yearago', 'S_last', 'S_growth', 'S_fx', 'year ago x latest growth, rate corrected', 'last half x usual season', 'last half x usual season x rate']
t.report('S_ratio', {"without the signal, Lenovo's earlier quarter allowed (decides)": no + ['S_early', 'earlier Lenovo quarter in dollars x rate of the whole half'], "the other reading, without Lenovo's earlier quarter": no})

# ------------------------------------------------------------------ MTR (private passenger table: averages only)
g = load('c_mtr'); R, F, b = g['R'], g['F'], g['back']; t = T('MTR, half-year Hong Kong rail revenue'); tot = lambda h: R[h]['total'] if h in R else None
def fare(h, base):
    w = {s: R[base][s] or 0 for s in g['SV']}; return (sum(w[s] * g['step'](h, base, s) for s in g['SV']) + tot(base) - sum(w.values())) / tot(base)
for h in g['counted']:
    f = dict(F[h]); L, Y = b(h, 1), b(h, 2); a = tot(h); f['last half x fare'] = tot(L) * fare(h, L); s = season(tot, h, b, 2); f['last half x usual season'] = s; f['last half x usual season x fare'] = s and s * fare(h, L)
    if 'year_ago_x_growth' in f and R[Y]['domestic'] and b(h, 3) in R and R[b(h, 3)]['domestic']: f['year ago x latest growth, fare corrected'] = f['year_ago_x_growth'] * fare(h, Y) / fare(L, b(h, 3))
    add = R['2018H2']['hsr'] / 100 * 181 if h == '2019H1' else R['2018H2']['hsr'] / 100 * 84 if h == '2019H2' else 0
    if 'year_ago_x_fare' in f: f['year ago x fare + new line, by days'] = f['year_ago_x_fare'] + add
    if 'year_ago_x_growth' in f: f['year ago x latest growth + new line, by days'] = f['year_ago_x_growth'] + (add if h == '2019H1' else 0)
    main = f.pop('MAIN'); t.add(h, abs(main / a - 1) * 100, **{k: None if v is None else abs(v / a - 1) * 100 for k, v in f.items() if k not in ('S1', 'S2', 'S3')})
t.report('last_x_total_passengers', {'without the signal': ['last_half', 'year_ago', 'year_ago_x_growth', 'avg_two_years', 'year_ago_x_fare', 'last half x fare', 'last half x usual season', 'last half x usual season x fare', 'year ago x latest growth, fare corrected', 'year ago x fare + new line, by days', 'year ago x latest growth + new line, by days']})

# ------------------------------------------------------------------ Getlink
g = load('c_getlink'); F, V, FX, vol = g['F'], g['REV'], g['FX'], g['vol']; t = T('Getlink, quarterly Shuttle revenue'); half = lambda a, c: .5 + .5 * FX[a] / FX[c]; leap = lambda p: 91 / 90 if p[5] == '1' and int(p[:4]) % 4 == 0 else 90 / 91 if p[5] == '1' and int(p[:4]) % 4 == 1 else 1.
def vg(x): v = vol(x); return (2 * v[0] + v[1]) / (2 * v[2] + v[3])
for p in g['C']:
    f = dict(F[p]); ya, l = qback(p, 4), qback(p, 1); f['two-year average with the pound'] = (V[ya] * half(p, ya) + V[qback(p, 8)] * half(p, qback(p, 8))) / 2
    cg = [V[x] / V[qback(x, 4)] / half(x, qback(x, 4)) for x in (qback(p, i) for i in (1, 2, 3, 4)) if x in V and qback(x, 4) in V]
    if len(cg) == 4: f['year ago, pound, average growth of last four'] = V[ya] * half(p, ya) * st.mean(cg)
    f['last quarter x usual season x pound'] = season(V.get, p, qback, 4) * half(p, l); f["year ago, pound, last quarter's growth per vehicle"] = V[ya] * half(p, ya) * cg[0] / vg(l)
    f['year ago x latest growth x leap day'] = f['year_ago_x_growth'] * leap(p); f['year ago x pound x leap day'] = f['year_ago_fx'] * leap(p); f['year ago x pound x latest growth x leap day'] = f['year_ago_fx_x_growth'] * leap(p) / leap(l)
    main = f.pop('MAIN'); t.add(p, abs(main / V[p] - 1) * 100, **{k: abs(v / V[p] - 1) * 100 for k, v in f.items() if k not in ('S1', 'S2', 'S3')})
t.report('all_vehicles', {'without the signal': g['PLAIN'] + ['two-year average with the pound', 'year ago, pound, average growth of last four', 'last quarter x usual season x pound', "year ago, pound, last quarter's growth per vehicle", 'year ago x latest growth x leap day', 'year ago x pound x leap day', 'year ago x pound x latest growth x leap day']})

print('-- checks added after the score: they are shown, they do not decide')
x = T('Getlink check')
for p in g['C']:
    ya = qback(p, 4); gr = [V[c] / V[qback(c, 4)] for c in (qback(p, i) for i in (1, 2)) if c in V and qback(c, 4) in V]; b0 = V[ya] * half(p, ya)
    f = {'year ago x half the latest growth': V[ya] * (1 + (gr[0] - 1) / 2), 'year ago x average of last two growths': V[ya] * st.mean(gr), 'halfway, year ago x growth with and without the pound': (F[p]['year_ago_x_growth'] + F[p]['year_ago_fx_x_growth']) / 2, 'year ago, pound, half the latest growth': b0 * (1 + (V[qback(p, 1)] / V[qback(p, 5)] / half(qback(p, 1), qback(p, 5)) - 1) / 2)}
    x.add(p, abs(F[p]['MAIN'] / V[p] - 1) * 100, **{k: abs(v / V[p] - 1) * 100 for k, v in f.items()})
for k in x.M:
    if k != 'MAIN': print(f'   {k:58s}{x.show(k)}')
for nm, idx in (('2016 to 2019', [i for i, p in enumerate(t.P) if p < '2020']), ('2024 on', [i for i, p in enumerate(t.P) if p > '2023'])):
    for k in ('year ago x latest growth x leap day', 'year ago x pound x latest growth x leap day', 'year_ago_fx'): r = t.rec(k, idx); print(f'   {nm}, {k:45s}{r[0]}/{r[1]} {r[3]:.2f} v {r[4]:.2f}%')

# ------------------------------------------------------------------ China Merchants Port
g = load('c_cmport', stop="print(f'{len(P)} halves"); P, R, E, b = g['P'], g['R'], g['E'], g['back']; val = lambda h: float(R.ports[h]) if h in R.index else None
days = lambda h: (181 + (int(h[:4]) % 4 == 0)) if h.endswith('1') else 184
for title, keep in (('13 half-years with proven dates (the record)', g['proven']), ('all 21 half-years', g['out'])):
    t = T('China Merchants Port, ' + title)
    for r in P[keep].itertuples():
        h, L, Y = r.half, b(r.half), b(r.half, 2); fx = lambda c, x=h: E.cny[x] / E.cny[c]; f = {k: getattr(r, k) for k in g['S'] + g['PA']}
        s = season(val, h, b, 2); two = val(b(h, 4))
        f |= {'last half x yuan': r.S_last * fx(L), 'year ago x yuan': r.S_yearago * fx(Y), 'year ago x latest growth, yuan corrected': r.S_growth * fx(Y) / fx(b(h, 3), L), 'last half x usual season': s, 'last half x usual season x yuan': s and s * fx(L), 'last half x days': r.S_last * days(h) / days(L), 'last half x days x yuan': r.S_last * days(h) / days(L) * fx(L),
              'two-year average': None if two is None else (r.S_yearago + two) / 2, 'last and year ago, halfway': (r.S_last + r.S_yearago) / 2}
        t.add(h, abs(r.form / r.actual - 1) * 100, **{k: None if v is None else abs(v / r.actual - 1) * 100 for k, v in f.items()})
    base = ['S_last', 'S_yearago', 'S_growth', 'last half x yuan', 'year ago x yuan', 'year ago x latest growth, yuan corrected', 'last half x usual season', 'last half x usual season x yuan', 'last half x days', 'last half x days x yuan', 'two-year average', 'last and year ago, halfway']
    full = [n for n in base if t.rec(n)[1] == len(t.P)]; hd = min(full, key=lambda n: t.rec(n)[4]); par = [i for i in range(len(t.P)) if t.M['S_pyoy'][i] is not None]
    for k in g['PA']: t.M[f'hardest, with the parent ({k}) in its place from 2019'] = [t.M[k][i] if i in par else t.M[hd][i] for i in range(len(t.P))]
    t.report('S_headlast', {'without the signal': base, "the study's own mixing rule for the parent's quarterly report (it replaces the hardest only if closer on those halves)": [f'hardest, with the parent ({k}) in its place from 2019' for k in g['PA']]})
    print(f'      halves with a parent report: {len(par)}; misses there: ours {st.mean(t.M["MAIN"][i] for i in par):.2f}, {hd} {st.mean(t.M[hd][i] for i in par):.2f}, ' + ', '.join(f'{k} {st.mean(t.M[k][i] for i in par):.2f} (we won {sum(t.M["MAIN"][i] < t.M[k][i] for i in par)})' for k in g['PA']))

# ------------------------------------------------------------------ Evergreen Marine
g = load('c_evergreen_marine'); F = g['run']('evergreen'); FIG = g['FIG']['evergreen']; pick = lambda p: FIG.get(p, {}).get('first print') or FIG.get(p, {}).get('year-ago column'); mg = lambda p: 100 * (1 - pick(p)[1] / pick(p)[0]) if pick(p) else None; rv = lambda p: pick(p)[0] if pick(p) else None
t = T('Evergreen Marine, gross margin', ' points')
for p in [p for p in F if not '2020' <= p[:4] <= '2023' and p != '2019Q1']:
    o = F[p]; f = {k: o.get(k) for k in g['RIV']}; l = qback(p); C, Rl = pick(l)[1], pick(l)[0]; l4 = [mg(qback(p, i)) for i in (1, 2, 3, 4)]; fuel = 1 + o['s'] * (g['P'](p) / g['P'](l) - 1); s = season(rv, p, qback, 4)
    f['last margin, oil on costs, revenue unchanged'] = 100 * (1 - C * fuel / Rl); f['average of last four'] = None if None in l4 else st.mean(l4); f['last margin + usual change of season'] = season(mg, p, qback, 4, False)
    if s: f['costs moving partly with revenue guessed from the season'] = 100 * (1 - C * (s / Rl) ** o['b_rival'] / s); f['the same with oil'] = 100 * (1 - C * fuel * (s / Rl) ** o['b_rival'] / s)
    t.add(p, abs(o['MAIN'] - o['actual']), **{k: None if v is None else abs(v - o['actual']) for k, v in f.items()})
t.report('part_moving', {'without the signal': ['last_quarter', 'year_ago', 'last_plus_change', 'last margin, oil on costs, revenue unchanged', 'average of last four', 'last margin + usual change of season', 'costs moving partly with revenue guessed from the season', 'the same with oil']})

# ------------------------------------------------------------------ Expeditors (private inputs: averages only)
d = pd.read_csv(ST / 'c_expeditors/data/periods.csv'); val = d.set_index('quarter').actual.to_dict().get; x = pd.read_csv(ST / 'c_expeditors/expeditors.csv').set_index('quarter'); early = (x.rev - x.cost).to_dict(); t = T('Expeditors, ocean net revenue (as first scored)')
for r in d[~d.quarter.str[:4].astype(int).between(2020, 2023)].to_dict('records'):
    f = {k: r[k] for k in ('last quarter', 'year ago', 'average of last four', 'last plus last change', 'year ago x latest growth', 'same quarter, two-year average', 'plain OOCL price with boxes')}
    f['halfway, last and average of four'] = (r['last quarter'] + r['average of last four']) / 2; f['last quarter x usual season'] = season(early.get, r['quarter'], qback, 4); t.add(r['quarter'], abs(r['MAIN'] / r['actual'] - 1) * 100, **{k: None if v is None else abs(v / r['actual'] - 1) * 100 for k, v in f.items()})
t.report('plain OOCL price with boxes', {'without the signal': [k for k in t.M if k not in ('MAIN', 'plain OOCL price with boxes')]})

# ------------------------------------------------------------------ Osaka Gas (private table: averages only)
g = load('c_japan_city_gas'); Q, RV, C, mon, bk = g['Q'], g['RIVALS'], g['C'], g['months'], g['back']; t = T('Osaka Gas, time lag profit', ' x100m yen')
def oil(k, extra):
    best = None
    for L in extra:
        for dl in range(1, 7):
            x = lambda j: st.mean(C[bk(m, L + dl)] - C[bk(m, L)] for m in mon(j)) / 1000
            try: X = [(x(j), Q[j]) for j in g['known'](k)]; now = x(k)
            except KeyError: continue
            b1 = g['ls_slope'](X); er = st.mean(abs(y - b1 * z) for z, y in X)
            if best is None or er < best[0]: best = (er, b1 * now)
    return best[1]
for k in [k for k in g['counted']() if not 2020 <= mon(k)[0][0] <= 2023]:
    f = {n: fn(k) for n, fn in RV.items()}; f['learned rule on crude oil in yen'] = oil(k, (0,)); f['learned rule on crude oil in yen, extra delay learned'] = oil(k, range(6)); t.add(g['name'](k), abs(g['main'](k) - Q[k]), **{n: None if v is None else abs(v - Q[k]) for n, v in f.items()})
t.report('price change, delay and slope fitted', {'without the signal': [n for n in t.M if n not in ('MAIN', 'price change, delay and slope fitted')]})

idx = [i for i, k in enumerate(t.P) if '2013-10' not in k]; r = t.rec('company forecast next, oil and yen updated', idx); print(f'   the same without October to December 2013, which had no lead: {r[0]}/{r[1]} {r[3]:.2f} v {r[4]:.2f}')

# ------------------------------------------------------------------ Luk Fook, Chow Sang Sang
g = load('c_luk_fook', stop="for c in ('lf', 'css'):"); gm, hbk, pch, rel = g['gm'], g['back'], g['pch'], g['rel']
def learned(c, h):
    """margin of last half + slope x (gold now against gold L months earlier); L from 1 to 12 and slope from earlier halves only (at least 6)"""
    G = g['G'].usd; x = lambda i, L: G[g['months'](i)].mean() / G[g['months'](i) - L].mean() - 1; gap = lambda i, L: x(i, L) - x(hbk(i), L); best = None
    for L in range(1, 13):
        X, Y, i = [], [], hbk(h)
        while pd.notna(gm(c, hbk(i))): X.append(gap(i, L)); Y.append(gm(c, i) - gm(c, hbk(i))); i = hbk(i)
        X, Y = np.array(X), np.array(Y)
        if len(X) < 6: return None
        s = X @ Y / (X @ X); er = ((Y - s * X) ** 2).mean()
        if best is None or er < best[0]: best = (er, gm(c, hbk(h)) + s * gap(h, L))
    return best[1]
for c, nm in (('lf', 'Luk Fook'), ('css', 'Chow Sang Sang')):
    P = g['run'](c); t = T(nm + ', half-year gross margin', ' points')
    for r in P[~P.half.str[:4].astype(int).between(2020, 2023)].itertuples():
        m = [gm(c, hbk(r.half, i)) for i in (1, 2, 3, 4)]; f = {s: getattr(r, s) for s in g['S']} | {'average of last two': st.mean(m[:2]), 'average of last four': st.mean(m), 'two-year average': (m[1] + m[3]) / 2, 'gold rule, delay and slope learned (own rebuild)': learned(c, r.half)}
        if pd.notna(r.company_no): f['last half, company number in its place'] = r.company_no
        else: f['last half, company number in its place'] = r.S_last
        t.add(r.half, abs(r.form - r.actual), **{k: None if v is None else abs(v - r.actual) for k, v in f.items()})
    no = ['S_last', 'last half, company number in its place', 'S_yearago', 'S_trend', 'average of last two', 'average of last four', 'two-year average']; t.report('O2', {'without the signal (the gold price is the signal)': no, 'the other reading: the gold price is a free step': no + ['O1', 'O2', 'gold rule, delay and slope learned (own rebuild)']})

# ------------------------------------------------------------------ Constellium (private table: averages only)
g = load('c_constellium'); ac = g['actual']; FIG = g['FIG']; t = T('Constellium, metal price lag', 'm')
for q in [q for q in sorted(FIG) if q >= '2016Q4' and FIG[q]['print'] == 'first' and not '2020' <= q[:4] <= '2023' and ac(q) is not None]:
    f, _ = g['forecasts'](q)
    if f['main'] is None or any(f[r] is None for r in g['RIVALS']): continue
    c = g['cur'](q); v = lambda x: ac(x, c); x = {k: f[k] for k in g['RIVALS']}; x['half last, half year ago'] = (f['last quarter'] + f['year ago']) / 2; x['last + usual change of season'] = season(v, q, qback, 4, False); t.add(q, abs(f['main'] - ac(q)), **{k: None if z is None else abs(z - ac(q)) for k, z in x.items()})
t.report('price slope', {'without the signal (the aluminium price is the signal)': [k for k in t.M if k not in ('MAIN', 'price slope')]})

# ------------------------------------------------------------------ Quinenco
g = load('c_quinenco'); S = g['S']; t = T('Quinenco, sales of Enex')
for q in g['COUNTED']:
    f = g['forecasts'](q) if q in S else None
    if f: t.add(q, abs(f['M'] / S[q] - 1) * 100, **{k: abs(f[k] / S[q] - 1) * 100 for k in g['RIV']}, **{'last quarter x usual season': None if (z := season(S.get, q, qback, 4)) is None else abs(z / S[q] - 1) * 100})
t.report('R6', {'without the signal (the fuel price is the signal)': ['R1', 'R2', 'R3', 'R4', 'last quarter x usual season'], 'the other reading: the fuel price is a free step': g['RIV'] + ['last quarter x usual season']})

# ------------------------------------------------------------------ Six European groups: pool rules of the study's frozen file
g = load('c_revenue_bridge'); R = [r for f in g['FIRMS'] for q in g['QS'] for r in [g['forecast'](f, q)[0]] if r]
for r in R:
    be = g['B'][r['g']]; v = r['out']['R3_constant_fx'] * (1 + be * r['dn'] / 100) / (1 + be * r['dl'] / 100); r['miss']['R3 + working days'] = abs(v / r['act'] - 1) * 100
def pool(R, rv):
    gs = g['FIRMS']; m = lambda k, f: st.mean(r['miss'][k] for r in R if r['g'] == f); w = sum(r['miss']['MAIN'] < r['miss'][rv] for r in R)
    own = sum(sum(r['miss']['MAIN'] < r['miss'][rv] for r in R if r['g'] == f) > sum(r['g'] == f for r in R) / 2 and m('MAIN', f) < m(rv, f) for f in gs); a, b = (st.mean(m(k, f) for f in gs) for k in ('MAIN', rv)); return w, len(R), a, b, own
print('\n######## Six European groups, quarterly revenue (pool)'); L8 = [r for r in R if r['q'] in g['LAST8']]
for rv in ('R3_constant_fx', 'R3 + working days'):
    w, n, a, b, own = pool(R, rv); x = pool(L8, rv); print(f'   {rv:22s}{w}/{n} {a:.2f} v {b:.2f}% ({a / b - 1:+.1%}), groups beaten {own} of 6; last 8 quarters {x[0]}/{x[1]} {x[2]:.2f} v {x[3]:.2f}   ' + ('CAUTION' if a <= .9 * b and w >= .5 * n and own >= 4 else 'SKIP'))

# ------------------------------------------------------------------ Importers and the stock clock: pool misses (private tables: averages only)
d = pd.read_csv(ST / 'c_importers_clock/data/out_detail.csv'); y = d.period_end.str[:4].astype(int); d = d[~y.between(2020, 2023)]; print(f'\n######## Importers (Clas Ohlson, Kid, Europris), gross margin: {len(d)} counted, average of the firms\' averages, points')
d['halfway, year ago and average of four'] = (d['year ago'] + d['average of last four']) / 2; riv = [c for c in d.columns[9:] if not c.startswith(('S1', 'S2', 'S3', 'flat', 'main', 'slope'))]
ms = lambda c: (d[c] - d.act).abs().groupby(d.firm).mean().mean(); won = lambda c: int(((d.main - d.act).abs() < (d[c] - d.act).abs()).sum())
for c in sorted(riv, key=ms): print(f'   {c:46s}{won(c)}/{len(d)} {ms("main"):.3f} v {ms(c):.3f}' + ('   uses the dollar rate (the signal)' if 'dollar' in c else ''))
d = pd.read_csv(ST / 'c_stock_clock/data/periods.csv'); d = d[d.counted.astype(str) == 'True']; ms = lambda c: (d[c] - d.actual).abs().groupby(d.firm).mean().mean() * 100; print(f'\n######## Stock clock, ten firms: {len(d)} counted, points')
for c in sorted(['last', 'year_ago', 'avg4', 'avg_year', 'trend', 'price_lag_year', 'price_gap_year'], key=ms): print(f'   {c:46s}{int(((d.main - d.actual).abs() < (d[c] - d.actual).abs()).sum())}/{len(d)} {ms("main"):.2f} v {ms(c):.2f}' + ('   uses the price (the signal)' if 'price' in c else ''))

# ------------------------------------------------------------------ borderline: Weichai, ENAV
d = pd.read_csv(ST / 'c_weichai/periods_a.csv'); d = d[~d.half.str[:4].astype(int).between(2020, 2023)]; t = T('Weichai, forklift segment (last 8 here = last 8 counted halves; the study used the calendar)')
for r in d.itertuples(): t.add(r.half, abs(r.form / r.actual - 1) * 100, **{k: abs(getattr(r, k) / r.actual - 1) * 100 for k in d.columns if k.startswith('S_')})
no = ['S_last', 'S_yearago', 'S_growth', 'S_fx', 'S_guid']; t.report('S_kqfx', {"KION's earlier quarter allowed (decides)": no + ['S_kq', 'S_kqfx'], "without KION's earlier quarter": no})
g = load('c_enav', 'score_all.py'); s = g['s']; c = g['build']('issue of October 2018'); t = T('ENAV, quarterly en-route revenue'); hard = min(s.RIV, key=lambda n: s.avg(c, n) if s.avg(c, n) is not None else 9e9); GU = ['price_x_guidance', 'price_x_guidance_rest']; m = s.miss
for p in c: gu = [m(p, n) for n in GU if n in s.F[p]]; t.add(p, m(p, 'MAIN'), **{n: m(p, n) for n in s.RIV if n in s.F[p]}, **{"hardest, ENAV's guidance and remarks in its place": g['closer'](p, hard), "hardest, ENAV's yearly guidance alone in its place": min(gu) if gu else m(p, hard)})
t.report("hardest, ENAV's guidance and remarks in its place", {"ENAV's own numbers, both readings": ["hardest, ENAV's guidance and remarks in its place", "hardest, ENAV's yearly guidance alone in its place"], 'simple forecasts': s.RIV})
