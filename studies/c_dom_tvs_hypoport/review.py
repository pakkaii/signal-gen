"""Independent re-scoring of Dom Development, TVS Motor and Hypoport, written from frozen_choices.json and frozen_amendment.json.
Does not import score.py or trio_score.py. Run: python -I -X utf8 review.py   (from the study folder). Only reads; prints."""
import csv, datetime as dt, math, statistics as st, sys
D = dt.date.fromisoformat
def rows(f): return list(csv.DictReader(open(f, encoding='utf-8-sig')))
def qi(s): return int(s[:4]) * 4 + int(s[5]) - 1            # quarter -> running number
def qs(i): return f'{i // 4}Q{i % 4 + 1}'
def fl(x): return float(x) if x not in ('', None) else None
OUT = lambda i: not 2020 <= i // 4 <= 2023
SIMPLE = ['last', 'yago', 'growth', 'avg2']

def revenue(co): return {qi(r['quarter']): dict(a=float(r['actual']), ev=D(r['event_date']), rep=D(r['report_date']), seg=fl(r.get('seg')), new=fl(r.get('restated'))) for r in rows(f'revenue_{co}.csv')}

def pub(R, k, fd):
    """revenue of quarter k if its report was out on the forecast date"""
    if k not in R or R[k]['rep'] > fd: return None
    r = R[k]; return r['new'] if r['new'] and fd >= D('2025-03-10') else r['a']
def simple(R, p, fd):
    v = lambda k: pub(R, k, fd); a, b, c, d = v(p - 1), v(p - 4), v(p - 5), v(p - 8)
    return dict(last=a, yago=b, growth=b * a / c if None not in (a, b, c) else None, avg2=(b + d) / 2 if None not in (b, d) else None)

# ------------------------------------------------------------------ forecasts
def dom(R=None, F=None, lag=6):
    R = R or revenue('dom'); F = F or {qi(r['quarter']): (float(r['flats']), D(r['date'])) for r in rows('dom_flats.csv')}
    N = {qi(r['TIME_PERIOD'].replace('-', '')): float(r['OBS_VALUE']) for r in rows('data/hpi_pl_new.csv') if r['OBS_VALUE']}; o = []
    for p in range(qi('2015Q1'), qi('2026Q3') + 1):
        H, fd = F[p]; L = [p - 1, p - 2, p - 3, p - 4]; assert all(F[k][1] <= fd and R[k]['rep'] <= fd for k in L)
        per = sum(R[k]['a'] for k in L) / sum(F[k][0] for k in L); price = N[p - lag] / st.mean(N[p - lag - j] for j in (1, 2, 3, 4)); u = lambda k: R[k]['a'] / F[k][0]
        o.append(dict(q=p, fd=fd, form=H * per * price, noprice=H * per, lastunit=H * u(p - 1), yago_side=H * u(p - 4) * u(p - 1) / u(p - 5), volgrowth=R[p - 4]['a'] * H / F[p - 4][0], act=R[p]['a'], ev=R[p]['ev'], **simple(R, p, fd)))
    return o

def fx():
    d = {}
    for r in rows('data/ecb_inr_usd.csv'):
        if r['OBS_VALUE']: d.setdefault(r['TIME_PERIOD'], {})[r['CURRENCY']] = float(r['OBS_VALUE'])
    q = {}
    for t, v in d.items():
        if len(v) == 2: q.setdefault(int(t[:4]) * 4 + (int(t[5:7]) - 1) // 3, []).append(v['INR'] / v['USD'])
    return {k: st.mean(v) for k, v in q.items()}
def units(): return {r['month']: r for r in rows('tvs_units.csv')}
def tvs(R=None, M=None, ev=1.8, tw=2.2):
    R = R or revenue('tvs'); M = M or units(); X = fx(); Q = {}
    for m, r in M.items(): Q.setdefault(int(m[:4]) * 4 + (int(m[5:]) - 1) // 3, []).append(r)
    def U(k): return [sum(float(r[c] or 0) for r in Q[k]) for c in ('two_dom', 'ev', 'two_exp', 'three')]
    def W(k, f=1.0): d, e, x, t = U(k); return d - e + ev * e + x * f + tw * t
    def C(k): d, e, x, t = U(k); return d + x + t
    o = []
    for p in range(qi('2015Q1'), qi('2026Q3') + 1):
        if len(Q.get(p, [])) < 3: continue
        fd = max(D(r['date']) for r in Q[p]); r1, r4 = pub(R, p - 1, fd), pub(R, p - 4, fd); assert r1 and r4
        o.append(dict(q=p, fd=fd, form=r1 * W(p, X[p] / X[p - 1]) / W(p - 1), units=r1 * C(p) / C(p - 1), nofx=r1 * W(p) / W(p - 1), volgrowth=r4 * C(p) / C(p - 4), act=R[p]['a'], ev=R[p]['ev'], asm=sum('assumed' in r['source'] for r in Q[p]), eye=sum('eye' in r['check'] for k in (p, p - 1) for r in Q[k]), **simple(R, p, fd)))
    return o

def hypo(R=None, basis=False, V=None):
    R = R or revenue('hypo'); V = V or {qi(r['quarter']): (fl(r['mort']), fl(r['total']), fl(r['mort_last']), D(r['date'])) for r in rows('hypo_volumes.csv')}; o = []
    for p in range(qi('2014Q1'), qi('2026Q3') + 1):
        if qs(p) in ('2024Q4', '2025Q1') and not basis: continue
        m, t, ml, fd = V[p]; m1, t1 = V[p - 1][:2]; m1 = ml or m1; g = m / m1 if m and m1 else t / t1; r1, s1 = pub(R, p - 1, fd), R[p - 1]['seg']; assert r1 and s1, qs(p)
        r4 = pub(R, p - 4, fd); o.append(dict(q=p, fd=fd, form=r1 + s1 * (g - 1), total=r1 + s1 * (t / t1 - 1), whole=r1 * g, volgrowth=r4 * t / V[p - 4][1] if r4 and p - 4 in V else None, act=R[p]['a'], ev=R[p]['ev'], **simple(R, p, fd)))
    return o

# ------------------------------------------------------------------ scoring
def miss(o, c): return abs(o[c] / o['act'] - 1) * 100
def avg(L, c):
    L = [o for o in L if o[c] is not None]; return st.mean(miss(o, c) for o in L) if L else float('nan')
def hardest(P):
    pre = [o for o in P[:-8] if OUT(o['q'])]; return min(SIMPLE, key=lambda s: avg(pre, s)), {s: round(avg(pre, s), 2) for s in SIMPLE}
def wins(L, f, s): return sum(miss(o, f) < miss(o, s) and (o['ev'] - o['fd']).days > 0 for o in L)
def verdict(P, f='form', s=None, say=True, tag=''):
    s = s or hardest(P)[0]; o, l = [x for x in P if OUT(x['q'])], P[-8:]
    w, n, wl = wins(o, f, s), len(o), wins(l, f, s); a, b, al, bl = avg(o, f), avg(o, s), avg(l, f), avg(l, s)
    v = 'worth building' if n >= 12 and w / n >= .7 and wl >= 5 and a < b and al < bl else 'caution' if a <= .9 * b and w / n >= .5 else 'skip'
    if say: print(f'  {tag:46} {f:9} v {s:7} {w}/{n} = {w / n:.0%}, miss {a:.2f} v {b:.2f}; last 8 {wl}/8, {al:.2f} v {bl:.2f} -> {v}')
    return w, n, wl, a, b, v
def compare(P, co, names):
    T = {r['quarter']: r for r in rows(f'out_{co}/periods.csv')}; bad = 0; big = 0.0
    for o in P:
        t = T[qs(o['q'])]
        for mine, theirs in names.items():
            x, y = o[mine], fl(t[theirs])
            if (x is None) != (y is None): bad += 1; print('  blank differs', qs(o['q']), mine); continue
            if x is None: continue
            big = max(big, abs(x / y - 1))
            if abs(x / y - 1) > 1e-4: bad += 1; print('  differs', qs(o['q']), mine, x, y)
        if str(o['fd']) != t['forecast_date'][:10] or str(o['ev']) != t['results_date'][:10]: bad += 1; print('  date differs', qs(o['q']))
    print(f'  {len(P)} quarters against {len(T)} in out_{co}/periods.csv: {bad} differences; largest relative gap {big:.1e}')

S = dict(last='S_last', yago='S_yearago', growth='S_growth', avg2='S_avg2y')
if __name__ == '__main__':
    d, t, h, h2 = dom(), tvs(), hypo(), hypo(basis=True)
    print('1. Same forecasts?'); compare(d, 'dom', dict(form='form', noprice='F_noprice', lastunit='F_lastflat', yago_side='F_yago', **S)); compare(t, 'tvs', dict(form='form', units='F_units', nofx='F_nofx', **S)); compare(h, 'hypo', dict(form='form', total='F_total', whole='F_whole', **S)); compare(h2, 'hypo_all', dict(form='form', **S))
    for n, P in (('Dom', d), ('TVS', t), ('Hypoport', h), ('Hypoport with the two quarters put back', h2)):
        print(f'\n{n}: {len(P)} quarters; hardest', hardest(P)); lead = [(o['ev'] - o['fd']).days for o in P]; print('  lead shortest', min(lead), 'median', st.median(lead), '; none:', [qs(o['q']) for o, L in zip(P, lead) if L <= 0])
        verdict(P, tag='main'); [verdict(P, s=s, tag='against every simple forecast') for s in SIMPLE]
        for f in ('noprice', 'lastunit', 'units', 'nofx', 'total', 'whole', 'volgrowth'):
            if f in P[-1]: verdict(P, f, tag='side form')

    # ---------------------------------------------------------------- fragility
    keep = lambda P, f: [o for o in P if f(o)]
    def cut(P, f, s, tag):
        """the main bar with some quarters removed; the last 8 stay the last 8 of the full table"""
        L = {o['q'] for o in P[-8:]}; o = [x for x in P if OUT(x['q']) and f(x)]; l = [x for x in P if x['q'] in L and f(x)]
        print(f'  {tag:58} {wins(o, "form", s)}/{len(o)} = {wins(o, "form", s) / len(o):.0%}, miss {avg(o, "form"):.2f} v {avg(o, s):.2f}; last 8 {wins(l, "form", s)}/{len(l)}')
    def duel(P, a, b):
        o = [x for x in P if OUT(x['q'])]; l = P[-8:]; w = lambda L: sum(miss(x, a) < miss(x, b) for x in L)
        print(f'  head to head, {a} beats {b}: {w(o)}/{len(o)}, miss {avg(o, a):.2f} v {avg(o, b):.2f}; last 8 {w(l)}/8, {avg(l, a):.2f} v {avg(l, b):.2f}')
    def spare(P, s):
        w, n, wl, a, b, v = verdict(P, s=s, say=False); print(f'  wins to spare: {w - math.ceil(.7 * n)} above 70%, {w - math.ceil(.5 * n)} above 50%, {wl - 5} above 5 of the last 8; miss is {a / b:.0%} of the rival')
    print('\n2. Dom, fragility'); spare(d, 'yago'); yr = lambda o: o['q'] // 4
    cut(d, lambda o: yr(o) != 2017, 'yago', 'without 2017'); cut(d, lambda o: yr(o) not in (2017, 2018), 'yago', 'without 2017 and 2018 (2018 leans on the 2017 flats)')
    cut(d, lambda o: o['q'] % 4 != 3, 'yago', 'without fourth quarters'); cut(d, lambda o: qs(o['q']) != '2024Q4', 'yago', 'without 2024Q4')
    B = {qi(r['quarter']): (float(r['flats']), D(r['date'])) for r in rows('dom_flats.csv')}
    def alt(**k): F = dict(B); [F.__setitem__(qi(q[1:]), (v, F[qi(q[1:])][1])) for q, v in k.items()]; return F
    verdict(dom(F=alt(_2024Q4=1681)), tag='2024Q4 without the 300 institutional flats'); verdict(dom(F=alt(_2025Q2=708)), tag='2025Q2 with the 97 institutional flats')
    verdict(dom(F=alt(_2017Q4=1511)), tag='the 39 flats missing from 2017 put in 2017Q4'); verdict(dom(F=alt(_2017Q2=674)), tag='the 39 flats put in 2017Q2')
    for g in (4, 5, 7, 8): verdict(dom(lag=g), tag=f'price {g} quarters earlier instead of 6')
    print('  what the volume alone does:'); [duel(d, 'form', x) for x in ('noprice', 'lastunit', 'volgrowth')]; verdict(d, s='volgrowth', tag='bar = year ago x growth in flats')

    print('\n3. TVS, fragility'); spare(t, 'growth')
    cut(t, lambda o: not o['asm'], 'growth', 'without quarters with an assumed date'); M = units(); mon = lambda q: [f'{q // 4}-{q % 4 * 3 + i:02d}' for i in (1, 2, 3)]
    touch = lambda o, w: any(w in M[m]['source'] or w in M[m]['check'] for k in (o['q'], o['q'] - 1) for m in mon(k))
    cut(t, lambda o: not touch(o, 'eye'), 'growth', 'without quarters leaning on hand-read months'); cut(t, lambda o: not touch(o, 'assumed') and not touch(o, 'eye'), 'growth', 'without hand-read or missing months')
    cut(t, lambda o: qs(o['q']) not in ('2016Q3', '2016Q4', '2017Q1', '2017Q2', '2017Q3'), 'growth', 'without 2016Q3 to 2017Q3')
    cut(t, lambda o: not qi('2016Q3') <= o['q'] <= qi('2018Q3'), 'growth', 'without 2016Q3 to 2018Q3 (every quarter using a late figure)')
    R = revenue('tvs'); [R[qi(q)].update(a=v) for q, v in (('2016Q3', 3726.31), ('2016Q4', 3239.55), ('2017Q1', 3139.22), ('2017Q2', 3799.81))]; g = tvs(R=R)
    verdict(g, tag='the four quarters gross, as first printed'); verdict(g, s='growth', tag='the same against S_growth'); print('  errors there:', {qs(o['q']): (round((o['form'] / o['act'] - 1) * 100, 1), round((o['growth'] / o['act'] - 1) * 100, 1)) for o in g if qi('2016Q3') <= o['q'] <= qi('2018Q3')})
    verdict(tvs(ev=1.0), tag='electric weighted like petrol'); verdict(tvs(tw=1.0), tag='three-wheelers weighted like two-wheelers'); verdict(tvs(ev=2.5), tag='electric 2.5'); verdict(tvs(tw=3.0), tag='three-wheelers 3.0')
    [duel(t, 'form', x) for x in ('units', 'nofx', 'volgrowth')]; verdict(t, s='units', tag='bar = last quarter x growth in units'); o = [x for x in t if OUT(x['q'])]
    print('  sign of the error, form outside 2020-23:', sum(x['form'] < x['act'] for x in o), 'too low of', len(o), '; last 8', sum(x['form'] < x['act'] for x in t[-8:]))

    print('\n4. Hypoport, fragility'); spare(h, 'last')
    cut(h, lambda o: o['q'] < h[-8]['q'], 'last', 'before the last 8'); cut(h, lambda o: yr(o) < 2020, 'last', 'before 2020'); cut(h, lambda o: yr(o) >= 2024, 'last', '2024 on')
    out = [x for x in h if OUT(x['q'])]; print('  lead outside 2020-23: median', st.median((x['ev'] - x['fd']).days for x in out), '; five days or fewer:', [qs(x['q']) for x in out if (x['ev'] - x['fd']).days <= 5])
    cut(h, lambda o: (o['ev'] - o['fd']).days >= 5, 'last', 'only quarters with a lead of 5 days or more')
    R = revenue('hypo'); R[qi('2023Q4')]['seg'] = 42.1 + 17.9; verdict(hypo(R=R), tag='2023Q4 segments as the frozen text words it (60.0)')
    V = {qi(r['quarter']): (fl(r['mort']), fl(r['total']), fl(r['mort_last']), D(r['date'])) for r in rows('hypo_volumes.csv')}; p = qi('2025Q2'); V[p] = (V[p][0], V[p][1], 38.35 - 17.97, V[p][3]); hv = hypo(V=V)
    verdict(hv, tag='2025Q1 mortgages as restated on 16 July 2025 (20.38)'); print('  2025Q2 form then', [round(x['form'], 2) for x in hv if x['q'] == p], 'instead of', [round(x['form'], 2) for x in h if x['q'] == p])
    R = revenue('hypo'); [R[qi(q)].update(seg=R[qi(q)]['a'] * 118.7 / 153.8) for q in ('2025Q4', '2026Q1', '2026Q2')]; verdict(hypo(R=R), tag='three segment figures we cannot check, share of 2025Q3')
    G = {}
    for r in rows('guidance.csv'): G.setdefault(int(r['year']), []).append((D(r['public']), fl(r['value'])))
    R = revenue('hypo')
    for x in h:
        if x['q'] % 4 == 3:
            c = [v for dd, v in sorted(G.get(yr(x), [])) if dd <= x['fd']]
            if c and c[-1]: q9 = c[-1] - sum(pub(R, x['q'] - i, x['fd']) for i in (1, 2, 3)); print(f"  {qs(x['q'])} yearly target less nine months {q9:.1f} ({(q9 / x['act'] - 1) * 100:+.1f}%), form {x['form']:.1f} ({(x['form'] / x['act'] - 1) * 100:+.1f}%), actual {x['act']}")
    print('  volume direction right (up or down) outside 2020-23:', sum((x['form'] > x['last']) == (x['act'] > x['last']) for x in out), 'of', len(out)); duel(h, 'form', 'total'); duel(h, 'form', 'whole')
