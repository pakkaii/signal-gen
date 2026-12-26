"""Recheck of Meridian Energy. List: lists/meridian.md. Offline; the study's own scorer is imported and its files are only read.   meridian.py > out_meridian.txt
The monthly table is private: only averages and counts are printed, nothing by half-year for a version with a line taken out."""
import os, pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; C = H.parent / 'c_meridian'; sys.path.insert(0, str(H)); from grade_cmb import Score
sys.dont_write_bytecode = True; sys.path.insert(0, str(C)); here = os.getcwd(); os.chdir(C); import score as s
N = s.N; day = s.day; half0 = s.half

def groups(r, standin):
    """NZ$ m of each group of lines, one cumulative column; they add up to the study's sum"""
    g = lambda k: N(r, k) or 0.0; whs = g('nzas') + g('deriv'); acq_p = g('gen_p') if standin else g('acq_spot'); new = N(r, 'cost_retail') is not None
    bess = g('bess') * g('cost_bess') if new else 0
    cost = g('ret_supply') * g('cost_retail') + g('nzas') * g('cost_whs') + g('deriv') * g('cost_fin') if new else (g('ret') + whs if standin else g('supply')) * g('cost_all')
    o = {'household and business sales': g('ret') * g('ret_p') / 1000, 'smelter and contract sales': whs * g('whs_p') / 1000, 'generation': g('gen') * g('gen_p') / 1000, 'hedges': g('acq') * (acq_p - g('acq_cost')) / 1000, 'cost to supply': -cost / 1000, 'close-outs': 0. if standin else g('closeouts'), 'demand response payments': g('dr'), 'battery cost': -bess / 1000}
    assert abs(sum(o.values()) - s.parts(r, standin)['S']) < 1e-6; return o
def tab(p, fd, standin):
    a = s.col(6, int(p[:4]), fd, standin, True)
    if a is None: return None
    A = groups(a, standin)
    if p.endswith('H1'): return A
    b = s.col(12, int(p[:4]), fd, standin, True); return None if b is None else {k: v - A[k] for k, v in groups(b, standin).items()}
def days(p):
    y = int(p[:4]); return (pd.Timestamp(y - 1, 12, 31) - pd.Timestamp(y - 1, 6, 30)).days if p.endswith('H1') else (pd.Timestamp(y, 6, 30) - pd.Timestamp(y - 1, 12, 31)).days
out = {}; G = ['household and business sales', 'smelter and contract sales', 'generation', 'hedges', 'cost to supply', 'close-outs', 'demand response payments', 'battery cost']
for p in s.counted:
    f = s.F[p]; fd, base, ls = f['_']; si = ls == 'stand-ins'; m = lambda x: s.known(x, fd); t, b = tab(p, fd, si), tab(base, fd, si); S, B = sum(t.values()), sum(b.values()); assert abs(m(base) + S - B - f['MAIN']) < 1e-9
    l1, l2, l3, ya, y2 = (s.back(p, i) for i in (1, 2, 3, 2, 4)); d = lambda x: days(p) / days(x); last = f['last_half']; assert m(l1) == last
    ch = [m(s.back(p, 2 * j)) / m(s.back(p, 2 * j + 1)) for j in (1, 2, 3) if m(s.back(p, 2 * j)) and m(s.back(p, 2 * j + 1))]; season = float(np.mean(ch)) if ch else 1.; sales = lambda z: z['household and business sales'] + z['smelter and contract sales']; gd = f.get('guidance')
    o = dict(actual=s.rep[p][1], MAIN=f['MAIN'], **{'plain sum (last step taken out)': f['S3']})
    o.update({f'main formula without {k}': m(base) + (S - t[k]) - (B - b[k]) for k in G}); o.update({f'plain sum without {k}': S - t[k] for k in ('hedges', 'close-outs', 'demand response payments')}); o['plain sum without close-outs and demand payments'] = S - t['close-outs'] - t['demand response payments']
    o.update({'one line: generation x price, latest ratio': f['generation_revenue'], 'one line: generation x price, year-ago ratio': f['generation_revenue_year_ago'], 'one line: year ago x growth in generation': f['generation_volume'], 'customer sales x latest ratio': m(base) * sales(t) / sales(b)})
    zy = tab(ya, fd, si); o.update({'swap: ratio in place of difference': f['S2'], 'swap: difference of a year ago': f.get('S1', np.nan), 'swap: year ago x growth in the sum': m(ya) * S / sum(zy.values()) if zy else np.nan})
    gx = f.get('year_ago_x_growth', np.nan); a2 = f.get('avg_two_years', np.nan)
    o.update({'last half': last, 'last half x days': last * d(l1), 'last half x usual season': last * season, 'last half, company forecast of 2013 put in': gd or last, 'last half x days, company forecast of 2013 put in': gd or last * d(l1), 'last half x usual season, company forecast of 2013 put in': gd or last * season,
        'year ago': m(ya), 'year ago x days': m(ya) * d(ya), 'year ago x latest growth': gx, 'year ago x latest growth x days': gx * d(ya) * days(l3) / days(l1), 'average of two years': a2, 'average of two years x days': (m(ya) * d(ya) + m(y2) * d(y2)) / 2 if m(y2) else np.nan,
        'average of last half and year ago': (last + m(ya)) / 2, 'average of last half and year ago, company forecast of 2013 put in': gd or (last + m(ya)) / 2, 'average of last half and year ago x days': (last * d(l1) + m(ya) * d(ya)) / 2})
    out[p] = o
os.chdir(here); P = pd.DataFrame(out).T; cols = [c for c in P if c != 'actual']; E = pd.DataFrame({c: (P[c] / P.actual - 1).abs() * 100 for c in cols}); Z = Score(E, '%')
same = {f'{a} without {k}': int(sum(abs(P[f'{a} without {k}'] - P[b]) > 1e-6)) for a, b in (('main formula', 'MAIN'), ('plain sum', 'plain sum (last step taken out)')) for k in G if f'{a} without {k}' in P}
Z.hide = {k for k, n in same.items() if n < 6} | {'plain sum without close-outs'}      # a line that matters in a few halves only could be worked back from the average miss
info = [c for c in cols if c.startswith('swap')]; SHORT = [c for c in cols if c.startswith(('plain sum', 'main formula without', 'one line', 'customer sales'))]; NOS = [c for c in cols if c not in SHORT + info + ['MAIN']]
x = Z.rec('MAIN', 'last half'); got = (x['w'], x['n'], x['w8'], round(x['a'], 2), round(x['b'], 2)); want = (12, 14, 7, 0.78, 7.04); print('recorded', want, ' rebuilt', got, ' same:', got == want); assert got == want
print("('average of the last two halves' is the same forecast as 'average of last half and year ago')")
print('halves of 14 in which taking a line out changes the forecast at all:', same)
Z.report('MAIN', SHORT, NOS, info)
ps = 'plain sum (last step taken out)'; full = [k for k in SHORT if same.get(k, 14) > 7]; h = Z.hardest(full); print('\nTHE SAME, LEAVING ASIDE LINES THAT DID NOT EXIST IN MOST HALVES (added after the scores)'); Z.views('MAIN', h, 'Grade B'); Z.fragile('MAIN', h, 'that grade B'); Z.views(h, Z.hardest(NOS), 'Best shorter form'); Z.fragile(h, Z.hardest(NOS), 'best shorter form'); print('\nThe plain sum against every forecast without the table'); [print('  ', Z.line(ps, r)) for r in sorted(NOS, key=lambda r: E[r].mean())]
r = Z.rec('MAIN', ps, E.index[E.index != '2015H2']); print('\nmain formula against plain sum without January to June 2015 (stand-in lines):', f"{r['w']} of {r['n']}, {r['a']:.2f} v {r['b']:.2f} -> {r['g']}")
q = [p for p in s.pand]; mm = lambda n: np.mean([s.miss(p, n) for p in q]); print('2020 to 2023, not counted: main', f"{mm('MAIN'):.2f}, plain sum {mm('S3'):.2f}, main closer in {sum(s.miss(p, 'MAIN') < s.miss(p, 'S3') for p in q)} of {len(q)}")
