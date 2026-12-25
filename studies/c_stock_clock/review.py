"""Independent review of the stock clock pool. Written from frozen_choices.json, sharing no code with score.py. Prints totals only; Hong Kong figures are read from data/ (local) and never printed."""
import json, math, re, csv, datetime as dt, collections, statistics as st, itertools, sys
import openpyxl, zipfile, io
B = __import__('pathlib').Path(__file__).resolve().parent
rd = lambda p: list(csv.DictReader(open(B / p, encoding='utf-8-sig')))
mi = lambda s: int(s[:4]) * 12 + int(s[5:7]) - 1; ms = lambda i: f'{i // 12}-{i % 12 + 1:02d}'; day = dt.date.fromisoformat
MEM = {r['firm']: r for r in rd('members.csv')}
def load_prices():
    r = rd('prices.csv'); return {c: {mi(x['month']): float(x[c]) for x in r if x[c]} for c in r[0] if c != 'month'}
PRICE = load_prices()
FIG = collections.defaultdict(dict)
for r in rd('figures.csv') + rd('data/figures_hk.csv'):
    assert mi(r['period']) not in FIG[r['firm']]
    FIG[r['firm']][mi(r['period'])] = dict(m=100 * (1 - float(r['cost']) / float(r['revenue'])), rev=float(r['revenue']), cost=float(r['cost']), inv=float(r['inventory']) if r['inventory'] else None, out=day(r['released'][:10]), seen=int(r['seen']), months=int(r['months']))
AGES = [30, 60, 90, 120, 180, 270]
def ppy(f): return int(MEM[f]['periods_per_year'])
def path(f, now):
    """prices known when period `now` is forecast; the last steel month is a repeat of the month before"""
    d = PRICE[MEM[f]['price'] + '_' + MEM[f]['currency']]; v = {k: x for k, x in d.items() if k <= now}
    if MEM[f]['price'].startswith('ippi') and now in v: v[now] = v[now - 1]
    return v
def stock_cost(v, D):
    out, c = {}, None
    for k in sorted(v): c = v[k] if c is None else c + min(1, 30.4 / D) * (v[k] - c); out[k] = c
    return out
def avg(v, end, n): return sum(v.get(end - i, math.nan) for i in range(n)) / n          # steel starts in 2010; pairs that need older prices drop out
def through_zero(xs, ys):
    sxx = sum(a * a for a in xs); b = sum(a * b for a, b in zip(xs, ys)) / sxx if sxx else 0
    return b, sum((y - b * x) ** 2 for x, y in zip(xs, ys)) / max(1, len(xs))
class Run:
    def __init__(s, share=None, fig=FIG, first='2012-01', firms=None, slope=1):
        s.F = fig; s.share = {f: float(MEM[f]['good_share']) for f in MEM} | (share or {}); s.firms = firms or list(fig); s.slope = slope; s.memo = {}; s.pm = {}; s.rows = []
        for f in s.firms:
            n = 12 // ppy(f)
            for p, a in sorted(fig[f].items()):
                before = [p - n * i for i in range(1, 5)]
                if ms(p) < first or not all(b in fig[f] for b in before) or p not in PRICE[MEM[f]['price'] + '_' + MEM[f]['currency']]: continue
                y, m = divmod(p + 1, 12); tenth = dt.date(y, m + 1, 10); d = max(tenth, fig[f][p - n]['out'])
                if a['out'] <= d: continue
                s.rows.append(dict(f=f, p=p, n=n, d=d, y=a['m'], out=a['out'], seen=a['seen'], v={}))
        s.rows.sort(key=lambda r: (r['d'], r['f']))
        for r in s.rows: s.one(r)
        for r in s.rows:
            e = [q for q in s.rows if q['out'] <= r['d']]; ok = len(e) >= 20; age = 90; b = 1
            if ok:
                by = collections.defaultdict(list); [by[q['f']].append(q) for q in e]
                age = min(AGES, key=lambda a: st.mean(st.mean(abs(q['v'][f'flat{a}'] - q['y']) for q in g) for g in by.values()))
                b, _ = through_zero([q['v']['main'] - q['v']['avg_year'] for q in e], [q['y'] - q['v']['avg_year'] for q in e])
            r['v']['flat_chosen'] = r['v'][f'flat{age}']; r['v']['B_slope'] = r['v']['avg_year'] + b * (r['v']['main'] - r['v']['avg_year'])
    def D(s, f, p):
        n = 12 // ppy(f); q = s.F[f]; a = [q[k]['inv'] for k in (p, p - n) if k in q and q[k]['inv']]; return min(400, max(15, st.mean(a) / q[p]['cost'] * n * 30.4))
    def clock(s, f, p, D, base):
        n = 12 // ppy(f); v = path(f, p); c = stock_cost(v, D); K = lambda e: avg(c, e, n) / avg(v, e, n); sh = s.share[f]
        return st.mean(s.F[f][i]['m'] - s.slope * sh * (100 - s.F[f][i]['m']) * (K(p) - K(i)) / K(i) for i in base)
    def dollar(s, f, p, D, base):
        n = 12 // ppy(f); v = path(f, p); c = stock_cost(v, D); K = lambda e: avg(c, e, n) / avg(v, e, n); o = []
        for i in base:
            k = 1 - s.F[f][i]['m'] / 100; g = s.share[f] * k; up = avg(v, p, n) / avg(v, i, n); rev = 1 + g / K(i) * (up - 1); o.append(100 * (1 - ((k - g) + g * (K(p) / K(i)) * up) / rev))
        return st.mean(o)
    def lev(s, f, e, L, gap, now):
        key = (f, e, L, gap, e == now)
        if key not in s.memo:
            n = 12 // ppy(f); v = path(f, e) if e == now else PRICE[MEM[f]['price'] + '_' + MEM[f]['currency']]; s.memo[key] = avg(v, e, n) / avg(v, e - L, n) - 1 if gap else math.log(avg(v, e - L, n))
        return s.memo[key]
    def hist(s, f, d, L, gap, year):
        n = 12 // ppy(f); k = ppy(f) if year else 1; o = []
        for e, a in s.F[f].items():
            b = [e - n * i for i in range(1, k + 1)]
            if a['out'] > d or not all(i in s.F[f] for i in b): continue
            mb = st.mean(s.F[f][i]['m'] for i in b); x = s.lev(f, e, L, gap, None) - sum(s.lev(f, i, L, gap, None) for i in b) / k
            if x == x: o.append((x, a['m'] - mb, s.share[f] * (100 - mb) / 100))
        return o
    def pool(s, d, gap, year):
        if (d, gap, year) not in s.pm:
            best = None
            for L in range(gap, 10):
                h = [x for f in s.firms for x in s.hist(f, d, L, gap, year)]
                b, e = through_zero([x[0] * x[2] for x in h], [x[1] for x in h]); best = min(best, (e, L, b)) if best else (e, L, b)
            s.pm[d, gap, year] = best if len(h) >= 20 else (0, 1, 0)
        return s.pm[d, gap, year]
    def rule(s, r, gap, year, pooled=False):
        f, p, n = r['f'], r['p'], r['n']; b = [p - n * i for i in range(1, (ppy(f) if year else 1) + 1)]; mb = st.mean(s.F[f][i]['m'] for i in b)
        own = {} if pooled else {L: s.hist(f, r['d'], L, gap, year) for L in range(gap, 10)}
        if pooled or min(map(len, own.values())) < 8: _, L, k = s.pool(r['d'], gap, year); k *= s.share[f] * (100 - mb) / 100
        else: _, L, k = min((through_zero([x[0] for x in h], [x[1] for x in h])[::-1][0], L, through_zero([x[0] for x in h], [x[1] for x in h])[0]) for L, h in own.items())
        return mb + k * (s.lev(f, p, L, gap, p) - st.mean(s.lev(f, i, L, gap, p) for i in b))
    def one(s, r):
        f, p, n = r['f'], r['p'], r['n']; q = s.F[f]; M = lambda i: q[p - n * i]['m']; k = ppy(f); yr = [p - n * i for i in range(1, k + 1)]; r['D'] = D = s.D(f, p - n); v = r['v']
        v['main'] = s.clock(f, p, D, yr); v['A_last'] = s.clock(f, p, D, yr[:1]); v['C_dollar'] = s.dollar(f, p, D, yr)
        for a in AGES: v[f'flat{a}'] = s.clock(f, p, a, yr)
        v['last'] = M(1); v['year_ago'] = M(k); v['avg4'] = st.mean(M(i) for i in range(1, 5)); v['avg_year'] = st.mean(M(i) for i in range(1, k + 1)); v['trend'] = 2 * M(1) - M(2)
        v['price_lag'], v['price_lag_year'], v['price_gap'], v['price_gap_year'], v['price_gap_pool'] = s.rule(r, 0, 0), s.rule(r, 0, 1), s.rule(r, 1, 0), s.rule(r, 1, 1), s.rule(r, 1, 1, True)
RIV = 'last year_ago avg4 avg_year trend price_lag price_lag_year price_gap price_gap_year price_gap_pool flat_chosen'.split()
def counted(r): return ms(r['p']) >= '2013-01' and not '2020' <= ms(r['p'])[:4] <= '2023'
def judge(rows, us='main', riv=RIV):
    g = collections.defaultdict(list); [g[r['f']].append(r) for r in rows]; e = lambda r, k: abs(r['v'][k] - r['y']); fm = {f: {k: st.mean(e(r, k) for r in q) for k in [us, *riv]} for f, q in g.items()}
    pool = {k: st.mean(x[k] for x in fm.values()) for k in [us, *riv]}; h = min(riv, key=pool.get); w = sum(e(r, us) < e(r, h) for r in rows); l8 = [e(r, us) < e(r, h) for q in g.values() for r in sorted(q, key=lambda r: r['p'])[-8:]]
    per = {}
    for f, q in g.items(): o = min(riv, key=fm[f].get); per[f] = dict(us=fm[f][us], them=fm[f][o], hard=o, w=sum(e(r, us) < e(r, o) for r in q), n=len(q)); per[f]['beats'] = per[f]['us'] < per[f]['them'] and per[f]['w'] >= per[f]['n'] / 2
    S = collections.defaultdict(list); [S[MEM[f]['story']].append(x) for f, x in per.items()]; sto = {k: dict(ratio=st.mean(x['us'] / x['them'] for x in q), w=sum(x['w'] for x in q), n=sum(x['n'] for x in q)) for k, q in S.items()}
    sb = sum(x['ratio'] < 1 and x['w'] >= x['n'] / 2 for x in sto.values()); fb = sum(x['beats'] for x in per.values()); most = fb > len(per) / 2 and sb > len(sto) / 2; n = len(rows)
    v = 'worth building' if pool[us] < pool[h] and w >= .7 * n and st.mean(l8) >= .625 and most else 'build with caution' if pool[us] <= .9 * pool[h] and w >= n / 2 and most else 'skip'
    return dict(us=pool[us], them=pool[h], hard=h, w=w, n=n, l8=st.mean(l8), fb=fb, nf=len(per), sb=sb, ns=len(sto), v=v, per=per, sto=sto, pool=pool)
def say(t, j): print(f"{t:46} {j['us']:.3f} v {j['them']:.3f} ({j['hard']}), won {j['w']}/{j['n']}, last 8 {j['l8']:.0%}, firms {j['fb']}/{j['nf']}, stories {j['sb']}/{j['ns']} -> {j['v']}")
def variant(changes=(), drop=()):
    g = {f: dict(q) for f, q in FIG.items()}
    for f, p, rev, cost, inv, out in changes: g[f][mi(p)] = dict(m=100 * (1 - cost / rev), rev=rev, cost=cost, inv=inv, out=day(out), seen=0, months=6)
    return g
def paper(name):
    r = next(x for x in rd('data/hk/raw.csv') if x['file'].startswith(name) and x['ok'] == 'True'); return {k: float(r[k]) for k in 'rev rev0 cost cost0 inv inv0'.split()}
def main():
    R = Run(); c = [r for r in R.rows if counted(r)]; J = judge(c); print(len(R.rows), 'firm-periods,', len(c), 'counted\n'); say('1. main formula, counted', J)
    print('   average miss of each rival:', ', '.join(f'{k} {v:.3f}' for k, v in sorted(J['pool'].items(), key=lambda x: x[1])))
    print('   by firm (ours, own hardest rival, won):'); [print(f"     {f:15} {x['us']:.2f} {x['them']:.2f} {x['hard']:15} {x['w']}/{x['n']}{'  ahead' if x['beats'] else ''}") for f, x in sorted(J['per'].items())]
    print('   by story (won, ratio of misses):', ', '.join(f"{k} {x['w']}/{x['n']} {x['ratio']:.2f}" for k, x in sorted(J['sto'].items())))
    yr = lambda r: int(ms(r['p'])[:4])
    for t, q in (('without the periods seen', [r for r in c if not r['seen']]), ('before 2020', [r for r in c if yr(r) < 2020]), ('2024 on', [r for r in c if yr(r) > 2023]), ('2020 to 2023, not counted', [r for r in R.rows if 2020 <= yr(r) <= 2023]), ('all from 2012', R.rows)): say('   ' + t, judge(q))
    print('   other versions named beforehand:'); [say('     ' + k, judge(c, k)) for k in ['A_last', 'B_slope', 'C_dollar'] + [f'flat{a}' for a in AGES]]
    lead = sorted((r['out'] - r['d']).days for r in c); print('   lead days: shortest', lead[0], 'middle', st.median(lead)); print('   right side of the last margin:', sum((r['v']['main'] > r['v']['last']) == (r['y'] > r['v']['last']) for r in c), 'of', len(c))
    print('\n2. Leave out one at a time, whole rule applied again')
    for name, key in (('firm', lambda r: r['f']), ('story', lambda r: MEM[r['f']]['story']), ('year', yr), ('calendar quarter', lambda r: r['p'] // 3), ('single firm-period', lambda r: (r['f'], r['p']))):
        o = [judge([r for r in c if key(r) != k]) for k in {key(r) for r in c}]; print(f"   each {name}: {collections.Counter(x['v'] for x in o)}; ratio of misses {min(x['us'] / x['them'] for x in o):.2f} to {max(x['us'] / x['them'] for x in o):.2f}")
    print('\n3. Share of the good in cost'); dflt = [f for f in MEM if float(MEM[f]['good_share']) in (.6, .9)]; full = {}
    for s in [i / 10 for i in range(0, 11)]:
        q = [r for r in Run(share={f: s for f in dflt}).rows if counted(r)]; x = judge(q); full[s] = x; say(f'   the {len(dflt)} guessed firms at {s:.1f}', x)
    for f in dflt: print(f"     {f:15} miss by share 0.0 to 1.0:", ' '.join(f"{full[s]['per'][f]['us']:.2f}" for s in full), f"| own hardest rival {J['per'][f]['them']:.2f}")
    best = {f: min((s for s in full if s >= .3), key=lambda s: full[s]['per'][f]['us']) for f in dflt}; x = judge([r for r in Run(share=best).rows if counted(r)]); print('   best share from 0.3 to 1.0 for each firm, picked AFTER seeing the results:', best); say('     the whole rule with those', x); print('     firms ahead:', [f for f, a in x['per'].items() if a['beats']])
    best = {f: min(full, key=lambda s: full[s]['per'][f]['us']) for f in dflt}; x = judge([r for r in Run(share=best).rows if counted(r)]); say('     the same, 0 allowed', x)
    for k, u in (('low', {'olympic': .75, 'russel': .75} | {f: .4 for f in dflt if f not in ('olympic', 'russel')}), ('high', {'olympic': 1., 'russel': 1.} | {f: .8 for f in dflt if f not in ('olympic', 'russel')})): say(f'   {k} guesses (0.75 or 1 for steel, 0.4 or 0.8 for others)', judge([r for r in Run(share=u).rows if counted(r)]))
    print('\n4. The two second halves left out')
    w16, w17 = paper('weiqiao_2017-08-11'), paper('weiqiao_2017-08-25'); h1 = FIG['weiqiao'][mi('2016-06')]; l25, l26 = paper('leoch_2026-04-01'), paper('leoch_2026-08-26'); g1 = FIG['leoch'][mi('2025-06')]
    A = [('weiqiao', '2016-12', w16['rev'] - h1['rev'], w16['cost'] - h1['cost'], w16['inv'], '2017-08-11'), ('leoch', '2025-12', l25['rev'] - g1['rev'], l25['cost'] - g1['cost'], l25['inv'], '2026-04-01')]
    def show(t, q):
        x = judge(q); say('   ' + t, x); [print(f"       {f}: {x['per'][f]['us']:.2f} v {x['per'][f]['them']:.2f}, won {x['per'][f]['w']}/{x['per'][f]['n']}") for f in ('weiqiao', 'leoch') if f in x['per']]
    show('both formed anyway, on mixed bases', [r for r in Run(fig=variant(A)).rows if counted(r)]); show('only Weiqiao formed anyway', [r for r in Run(fig=variant(A[:1])).rows if counted(r)]); show('only Leoch formed anyway', [r for r in Run(fig=variant(A[1:])).rows if counted(r)])
    B_ = [('weiqiao', '2016-06', w17['rev0'], w17['cost0'], h1['inv'], '2016-08-19'), ('weiqiao', '2016-12', w16['rev'] - w17['rev0'], w16['cost'] - w17['cost0'], w16['inv'], '2017-08-11'), ('leoch', '2025-06', l26['rev0'], l26['cost0'], g1['inv'], '2025-08-29'), ('leoch', '2025-12', l25['rev'] - l26['rev0'], l25['cost'] - l26['cost0'], l25['inv'], '2026-04-01')]
    jump = {('weiqiao', mi('2016-06')), ('weiqiao', mi('2016-12')), ('leoch', mi('2025-06')), ('leoch', mi('2025-12'))}
    show('same basis, first half from the next paper', [r for r in Run(fig=variant(B_)).rows if counted(r) and (r['f'], r['p']) not in jump]); show('without Weiqiao', [r for r in c if r['f'] != 'weiqiao']); show('without Weiqiao and Leoch', [r for r in c if r['f'] not in ('weiqiao', 'leoch')])
    print('\n5. Rivals nobody named, and other checks')
    for r in R.rows: k = ppy(r['f']); q = R.F[r['f']]; r['v']['half_half'] = (r['v']['last'] + r['v']['avg_year']) / 2; r['v']['half_price'] = (r['v']['last'] + r['v']['price_lag_year']) / 2
    x = judge(c, riv=RIV + ['half_half', 'half_price']); print('   half last period, half average of the year', round(x['pool']['half_half'], 3), '; half last period, half price_lag_year', round(x['pool']['half_price'], 3)); say('   with these two among the rivals', x)
    x = [r for r in Run(first='2010-01').rows if counted(r)]; say('   choices trained on 2011 as well', judge(x))
    for k in (.25, .5, .75): say(f'   slope {k} instead of 1', judge([r for r in Run(slope=k).rows if counted(r)]))
    by = collections.defaultdict(list); [by[r['f']].append(r) for r in c]
    print('   clock against the plain average of the year:'); 
    for f, q in sorted(by.items()): a = [r['v']['main'] - r['v']['avg_year'] for r in q]; b = [r['y'] - r['v']['avg_year'] for r in q]; print(f"     {f:15} slope {through_zero(a, b)[0]:+.2f}, right side {sum(i * j > 0 for i, j in zip(a, b))}/{len(q)}, miss {J['per'][f]['us']:.2f} v {st.mean(abs(i) for i in b):.2f}, stock days {st.mean(r['D'] for r in q):.0f}")
    big = max(c, key=lambda r: abs(r['v']['main'] - r['y']) - abs(r['v']['avg_year'] - r['y'])); print('   largest loss against that average:', big['f'], ms(big['p'])[:4], round(abs(big['v']['main'] - big['y']) - abs(big['v']['avg_year'] - big['y']), 1))
    alerts(c)
def alerts(rows):
    import html
    N = dict(fountain='fountain_set', jiangnan='jiangnan', leoch='leoch', texhong='texhong', weiqiao='weiqiao'); before, early, n = set(), set(), 0
    for k, f in N.items():
        d = json.load(open(B / f'data/hk/list_{k}.json', encoding='utf-8')); d = d.get('result') or d; d = json.loads(d) if isinstance(d, str) else d
        A = [dt.datetime.strptime(x['DATE_TIME'][:10], '%d/%m/%Y').date() for x in d if re.search(r'profit (warning|alert)|estimated (improve|loss|increase|decrease)', html.unescape(x['TITLE']), re.I)]
        for r in rows:
            if r['f'] != f: continue
            n += 1; end = dt.date((r['p'] + 1) // 12, (r['p'] + 1) % 12 + 1, 1)
            for a in A:
                if end - dt.timedelta(45) <= a < r['out']: before.add((f, r['p'])); early |= {(f, r['p'])} if a <= r['d'] else set()
    print(f'\n6. Profit alerts of the Hong Kong firms (titles on the disk, 45 days before the end of the period up to the results)\n   counted half-years {n}; with an alert before the results {len(before)}; with one by the forecast date {len(early)}')
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
