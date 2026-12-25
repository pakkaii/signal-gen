"""Scores the frozen forecast of Meridian's half-yearly New Zealand energy margin. Nothing is fitted.
Reads data/lines.csv (monthly table, local), margin.csv (reported figures) and guidance.csv.
lines.csv: report (yymm), printed, span (6 or 12), year (financial year), set (full/standin), then the lines.
margin.csv: period (2015H1 = July to December 2014), margin_nzd_m, printed, kind (first print / comparative)."""
import csv, datetime as dt, random, statistics as st, sys, os
day = dt.date.fromisoformat
def rd(f): return list(csv.DictReader(open(f, encoding='utf-8'))) if os.path.exists(f) else []
N = lambda r, k: float(r[k]) if r.get(k) not in (None, '') else None

def parts(r, standin):
    """dollar value of each line, NZ$ m, for a cumulative column"""
    g = lambda k: N(r, k); whs = g('nzas') + g('deriv')
    acq_p = g('gen_p') if standin else g('acq_spot'); clo = 0.0 if standin else g('closeouts')
    if g('cost_retail') is not None:
        cost = g('ret_supply') * g('cost_retail') + g('nzas') * g('cost_whs') + g('deriv') * g('cost_fin') + (g('bess') or 0) * (g('cost_bess') or 0)
    else: cost = (g('ret') + whs if standin else g('supply')) * g('cost_all')
    return {'S': (g('ret') * g('ret_p') + whs * g('whs_p') + g('gen') * g('gen_p') + g('acq') * (acq_p - g('acq_cost')) - cost) / 1000 + clo + (g('dr') or 0),
            'genrev': g('gen') * g('gen_p') / 1000, 'gen': g('gen')}

L = rd('data/lines.csv')
def nxt(p): y, h = int(p[:4]), p[4:]; return f'{y}H2' if h == 'H1' else f'{y+1}H1'
def back(p, n=1):
    i = int(p[:4]) * 2 + (p[4:] == 'H2') - n; return f'{i//2}H{i%2+1}'
def col(span, year, fd, standin, own):
    """the column for a span; own=True: the year's own report, else the comparative printed a year later"""
    c = [r for r in L if int(r['span']) == span and int(r['year']) == year and day(r['printed']) < fd]
    c = [r for r in c if standin or r['acq_spot'] != '']
    return min(c, key=lambda r: r['printed']) if c else None      # as printed at the time, first
def half(p, fd, standin):
    y = int(p[:4]); a = col(6, y, fd, standin, True)
    if a is None: return None
    A = parts(a, standin)
    if p.endswith('H1'): return A
    b = col(12, y, fd, standin, True)
    if b is None: return None
    B = parts(b, standin); return {k: B[k] - A[k] for k in A}

first, comp = {}, {}
for r in rd('margin.csv'): (first if r['kind'] == 'first print' else comp).setdefault(r['period'], []).append((day(r['printed']), float(r['margin_nzd_m'])))
def known(p, fd):
    for d in (first, comp):
        c = [x for x in d.get(p, []) if x[0] < fd]
        if c: return min(c)[1]
rep = {p: min(v) for p, v in first.items()}
def own_report(p):
    ym = f"{int(p[2:4]) - 1:02d}12" if p.endswith('H1') else f"{int(p[2:4]):02d}06"
    r = [r for r in L if r['report'] == ym]; return day(r[0]['printed']) if r else None

def forecasts(p):
    d = own_report(p)
    if d is None: return None
    fd = d + dt.timedelta(1); o = {}
    full = half(p, fd, False); standin = full is None or p == '2015H2'
    s = half(p, fd, standin)
    if s is None: return None
    known_halves = sorted((x for x in set(first) | set(comp) if x < p and known(x, fd) is not None), reverse=True)
    if not known_halves: return None
    def resid(x):
        z = half(x, fd, standin); m = known(x, fd)
        return None if z is None or m is None else (m - z['S'], m / z['S'], m / z['genrev'], z)
    base = next((x for x in known_halves if resid(x)), None)
    if base: o['MAIN'] = s['S'] + resid(base)[0]; o['S2'] = s['S'] * resid(base)[1]
    ya = back(p, 2); m = lambda x: known(x, fd)
    if resid(ya): o['S1'] = s['S'] + resid(ya)[0]
    o['S3'] = s['S']; last = known_halves[0]
    o['last_half'] = m(last)
    if m(ya):
        o['year_ago'] = m(ya)
        if m(back(last, 2)): o['year_ago_x_growth'] = m(ya) * m(last) / m(back(last, 2))
        if m(back(p, 4)): o['avg_two_years'] = (m(ya) + m(back(p, 4))) / 2
    def g(x):      # generation lines exist in every report, so either treatment gives them
        return half(x, fd, True)
    if g(last): o['generation_revenue'] = s['genrev'] * m(last) / g(last)['genrev']
    if m(ya) and g(ya):
        o['generation_revenue_year_ago'] = s['genrev'] * m(ya) / g(ya)['genrev']; o['generation_volume'] = m(ya) * s['gen'] / g(ya)['gen']
    c = [r for r in rd('guidance.csv') if r['period'] == p and r['rival_margin_nzd_m'] and day(r['printed']) < fd]
    if c: o['guidance'] = float(max(c, key=lambda r: r['printed'])['rival_margin_nzd_m'])
    o['_'] = (fd, base, 'stand-ins' if standin else 'full')
    return o

US = ['MAIN', 'S1', 'S2', 'S3']
RIV = ['last_half', 'year_ago', 'year_ago_x_growth', 'avg_two_years', 'generation_revenue', 'generation_revenue_year_ago', 'generation_volume']
F = {p: forecasts(p) for p in sorted(rep)}; F = {p: f for p, f in F.items() if f and all(k in f for k in ('MAIN', 'last_half', 'year_ago'))}
EARLY = {'2025H1'}          # the monthly report printed a (different) weekly margin for this half
def end(p): return int(p[:4]) - (p.endswith('H1'))
miss = lambda p, n: abs(F[p][n] / rep[p][1] - 1) * 100 if n in F[p] else None
allout = [p for p in F if not 2020 <= end(p) <= 2023]; counted = [p for p in allout if p not in EARLY]; pand = [p for p in F if 2020 <= end(p) <= 2023]
def avg(ps, n):
    v = [miss(p, n) for p in ps]; return sum(v) / len(v) if v and None not in v else None
def table(name, ps, hard):
    if not ps: return
    print(f'\n== {name}: {len(ps)} halves, {ps[0]} to {ps[-1]}')
    for n in US + RIV + ['guidance']:
        ok = [p for p in ps if n in F[p]]
        if ok: print(f'  {n:28s} n={len(ok):2d}  average miss {avg(ok, n):6.2f}%   MAIN on the same halves {avg(ok, "MAIN"):5.2f}%, wins {sum(miss(p, "MAIN") < miss(p, n) for p in ok)} of {len(ok)}')
    for v in US:
        vs = [p for p in ps if v in F[p] and hard in F[p]]
        if vs: print(f'  {v} against {hard}: won {sum(miss(p, v) < miss(p, hard) for p in vs)} of {len(vs)}, {avg(vs, v):.2f}% v {avg(vs, hard):.2f}%')
    co = lambda p: min(miss(p, hard), miss(p, 'guidance')) if 'guidance' in F[p] else miss(p, hard)
    print(f"  guidance put in where closer: MAIN won {sum(miss(p, 'MAIN') < co(p) for p in ps)} of {len(ps)}, {avg(ps, 'MAIN'):.2f}% v {sum(map(co, ps)) / len(ps):.2f}%")

if __name__ == '__main__':
    print('halves counted:', len(counted), counted)
    hard = min((n for n in RIV if avg(counted, n) is not None), key=lambda n: avg(counted, n)); print('hardest simple forecast on the counted halves:', hard)
    print('\nhalf    reported  forecast date  results     days base    lines     ' + ' '.join(f'{n[:11]:>11s}' for n in US + RIV + ['guidance']))
    with open('periods.csv', 'w', newline='', encoding='utf-8') as h:
        w = csv.writer(h); w.writerow(['period', 'reported_nzd_m', 'forecast_date', 'results_date', 'lead_days', 'base_half', 'lines', 'counted'] + [n + '_miss_pct' for n in US + RIV + ['guidance']])
        for p, f in F.items():
            fd, base, ls = f['_']; r = [(f[n] / rep[p][1] - 1) * 100 if n in f else None for n in US + RIV + ['guidance']]; ld = (rep[p][0] - fd).days
            print(p, f'{rep[p][1]:8.0f}  {fd}    {rep[p][0]}  {ld:3d}  {base}  {ls:9s}', ' '.join(' ' * 11 if x is None else f'{x:+10.1f}%' for x in r))
            w.writerow([p, rep[p][1], fd, rep[p][0], ld, base, ls, 'yes' if p in counted else 'no'] + ['' if x is None else f'{x:.1f}' for x in r])
    table('COUNTED (outside 2020 to 2023)', counted, hard); table('last 8 counted', counted[-8:], hard); table('2015 to 2019', [p for p in counted if end(p) < 2020], hard); table('2024 on', [p for p in counted if end(p) > 2023], hard)
    table('with July to December 2024 added', allout, hard); table('without July to December 2025 (seen beforehand)', [p for p in counted if p != '2026H1'], hard)
    table('2020 to 2023, not counted', pand, hard); table('everything', list(F), hard)
    for k in ('H1', 'H2'): table(k + ' only', [p for p in counted if p.endswith(k)], hard)
    print("\nleave one out: MAIN's miss, the rival's miss, wins")
    for x in counted:
        ps = [p for p in counted if p != x]; print('  without', x, f"{avg(ps, 'MAIN'):.2f}% {avg(ps, hard):.2f}%", sum(miss(p, 'MAIN') < miss(p, hard) for p in ps), 'of', len(ps))
    random.seed(1); w = [sum(abs(F[p]['MAIN'] * (1 + random.gauss(0, .01)) / rep[p][1] - 1) * 100 < miss(p, hard) for p in counted) for _ in range(5000)]
    print('with 1% random error: middle wins', st.median(w), ' share of trials with 70% or more won', round(sum(x >= .7 * len(counted) for x in w) / len(w), 2))
