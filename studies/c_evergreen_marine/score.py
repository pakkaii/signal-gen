"""Scores the frozen forecast of quarterly gross margin (frozen_choices.json). Reads figures.csv, shares.csv and data/ (oil, currency).
figures.csv: company, period (2014Q2), revenue, cost (NT$ thousand, single quarter), printed (date in the report), kind (first print / year-ago column), link."""
import csv, json, math, datetime as dt, re, sys
import openpyxl
FZ = json.load(open('frozen_choices.json', encoding='utf-8')); day = dt.date.fromisoformat
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8')))
idx = lambda p: int(p[:4]) * 4 + int(p[5]) - 1
nam = lambda i: f'{i // 4}Q{i % 4 + 1}'
back = lambda p, n=1: nam(idx(p) - n)
avg = lambda v: sum(v) / len(v)

oil = {}
for r in openpyxl.load_workbook('data/CMO-Historical-Data-Monthly.xlsx', read_only=True, data_only=True)['Monthly Prices'].iter_rows(values_only=True):
    if r[0] and re.fullmatch(r'\d{4}M\d\d', str(r[0])): oil[int(r[0][:4]) * 12 + int(r[0][5:]) - 1] = float(r[1])
def P(p):      # three months ending one month before the quarter ends
    e = idx(p) * 3 + 1; return avg([oil[e - k] for k in range(3)])
fx = {}
for d, v in re.findall(r'(\d{1,2}-[A-Z]{3}-\d{2})\s*</t[hd]>\s*<td[^>]*>\s*([\d.]+|ND)', open('data/h10_twd.htm', encoding='utf-8', errors='replace').read()):
    if v != 'ND':
        t = dt.datetime.strptime(d.title(), '%d-%b-%y').date(); fx.setdefault(f'{t.year}Q{(t.month + 2) // 3}', []).append(float(v))
X = {k: avg(v) for k, v in fx.items()}
SH = [(day(r['printed']), float(r['fuel_share_pct']) / 100, r['source']) for r in rd('shares.csv')]
def share(fd):
    own = [x for x in SH if x[0] < fd and x[2] == 'evergreen']; return max(own or [x for x in SH if x[0] < fd])[1]
def fdate(p):
    y, q = int(p[:4]), int(p[5]); return dt.date(y + (q == 4), 1 if q == 4 else q * 3 + 1, 11)

FIG = {}
for r in rd('figures.csv'): FIG.setdefault(r['company'], {}).setdefault(r['period'], {})[r['kind']] = (float(r['revenue']), float(r['cost']), day(r['printed']), r['link'])
def slope(xy): return sum(x * y for x, y in xy) / sum(x * x for x, y in xy)
SIDE = ['S1_fuel_only', 'S2_dollar_only', 'S3_volume']; RIV = ['last_quarter', 'year_ago', 'last_plus_change', 'obvious', 'part_moving']

def run(co):
    f = FIG[co]; g = lambda p: f[p].get('first print') or f[p].get('year-ago column') if p in f else None
    first = lambda p: f.get(p, {}).get('first print'); m = lambda p: 100 * (1 - g(p)[1] / g(p)[0]) if g(p) else None
    def cost_main(p, s):     # NT$ cost forecast for p from the quarter before
        l = back(p); return g(l)[1] / X[l] * (1 + s * (P(p) / P(l) - 1)) * X[p]
    out = {}
    for p in sorted(f):
        l = back(p)
        if not first(p) or not first(l): continue
        fd = fdate(p); R, C, pr, _ = first(p); assert first(l)[2] < fd, (p, 'last report not in print')
        s = share(fd); Rl, Cl = first(l)[:2]; o = {'actual': m(p), 'fd': fd, 'printed': pr, 's': s}
        mg = lambda c: 100 * (1 - c / R)
        o['MAIN'] = mg(cost_main(p, s)); o['S2_dollar_only'] = mg(cost_main(p, 0)); o['S1_fuel_only'] = mg(Cl * (1 + s * (P(p) / P(l) - 1)))
        hist = [q for q in sorted(f) if q < p and g(q) and g(back(q))]
        a = [(math.log(g(q)[0] / g(back(q))[0]), math.log(g(q)[1] / g(back(q))[1])) for q in hist]
        b = [(math.log(g(q)[0] / X[q] / g(back(q))[0] * X[back(q)]), math.log(g(q)[1] / cost_main(q, share(max(fdate(q), dt.date(2014, 4, 11)))))) for q in hist]
        if len(hist) >= 4:
            o['b_rival'], o['b_side'] = slope(a), slope(b)
            o['part_moving'] = mg(Cl * (R / Rl) ** o['b_rival']); o['S3_volume'] = mg(cost_main(p, s) * (R / X[p] / Rl * X[l]) ** o['b_side'])
        o['last_quarter'] = m(l); o['obvious'] = mg(Cl)
        if m(back(p, 4)) is not None: o['year_ago'] = m(back(p, 4))
        if m(back(p, 2)) is not None: o['last_plus_change'] = 2 * m(l) - m(back(p, 2))
        out[p] = o
    return out

def ms(F, ps, n): v = [abs(F[p][n] - F[p]['actual']) for p in ps if n in F[p]]; return avg(v) if len(v) == len(ps) and v else None
def table(name, F, ps, hard):
    if not ps: return
    print(f'\n== {name}: {len(ps)} quarters, {ps[0]} to {ps[-1]}')
    for n in ['MAIN'] + SIDE + RIV:
        ok = [p for p in ps if n in F[p]]
        if not ok: continue
        e = lambda p, k: abs(F[p][k] - F[p]['actual'])
        dirs = sum((F[p][n] - F[p]['last_quarter']) * (F[p]['actual'] - F[p]['last_quarter']) > 0 for p in ok)
        print(f'  {n:18s} n={len(ok):2d}  miss {ms(F, ok, n):6.2f} pts   MAIN won {sum(e(p, "MAIN") < e(p, n) for p in ok):2d}   it won against {hard} {sum(e(p, n) < e(p, hard) for p in ok if hard in F[p]):2d}   right direction {dirs}')

if __name__ == '__main__':
    per = []
    for co in ('evergreen', 'wan_hai', 'yang_ming'):
        if co not in FIG: continue
        F = run(co); seen = set(FZ['seen_sets_for_the_scorer'][co]); norm = [p for p in F if not '2020' <= p[:4] <= '2023']; cnt = [p for p in norm if p != '2019Q1']
        hard = min((n for n in RIV if ms(F, cnt, n) is not None), key=lambda n: ms(F, cnt, n))
        print(f'\n######## {co}: {len(cnt)} counted quarters; hardest simple forecast: {hard}')
        print('period   actual  ' + ' '.join(f'{n[:9]:>9s}' for n in ['MAIN'] + SIDE + RIV) + '   share b_riv b_side  lead')
        for p, o in F.items():
            print(p, f"{o['actual']:7.2f}  " + ' '.join(f'{o[n]:9.2f}' if n in o else ' ' * 9 for n in ['MAIN'] + SIDE + RIV), f"{o['s']:7.3f} {o.get('b_rival', float('nan')):5.2f} {o.get('b_side', float('nan')):5.2f}  {(o['printed'] - o['fd']).days:4d}" + ('' if p in cnt else '  not counted') + ('  seen' if p in seen else ''))
            per.append([co, p, f"{o['actual']:.2f}", o['fd'], o['printed'], (o['printed'] - o['fd']).days, 'yes' if p in cnt else 'no', 'yes' if p in seen else 'no'] + [f'{o[n]:.2f}' if n in o else '' for n in ['MAIN'] + SIDE + RIV])
        table('COUNTED', F, cnt, hard); table('last 8', F, cnt[-8:], hard); table('2014 to 2019', F, [p for p in cnt if p < '2020'], hard); table('2024 on', F, [p for p in cnt if p > '2023Q4'], hard)
        table('without quarters seen in any form', F, [p for p in cnt if p not in seen], hard); table('with 2019Q1', F, norm, hard); table('2020 to 2023, not counted', F, [p for p in F if '2020' <= p[:4] <= '2023'], hard)
        for q in '1234': table('quarter ' + q, F, [p for p in cnt if p[5] == q], hard)
        print('\nleave one out: MAIN, rival, wins'); e = lambda p, n: abs(F[p][n] - F[p]['actual'])
        for x in cnt: ps = [p for p in cnt if p != x]; print('  without', x, f"{ms(F, ps, 'MAIN'):.2f} {ms(F, ps, hard):.2f}", sum(e(p, 'MAIN') < e(p, hard) for p in ps), 'of', len(ps))
    with open('periods.csv', 'w', newline='', encoding='utf-8') as h:
        w = csv.writer(h); w.writerow(['company', 'period', 'actual_margin_pct', 'forecast_date', 'report_date', 'lead_days', 'counted', 'seen_in_some_form'] + ['MAIN'] + SIDE + RIV); w.writerows(per)
