"""After the first score: how much rests on each assumption. Nothing here can change the verdict.   checks.py > out_checks.txt"""
import contextlib, io, pathlib
H = pathlib.Path(__file__).resolve().parent; SRC = (H / 'score.py').read_text(encoding='utf-8').replace("P.to_csv(H / 'periods.csv'", "0 and P.to_csv(H / 'periods.csv'").replace('pathlib.Path(__file__).resolve().parent', 'H0').replace("sys.stdout.reconfigure(encoding='utf-8'); ", '')
def run(*subs):
    s = SRC
    for a, b in subs: assert a in s, a; s = s.replace(a, b)
    ns = {'H0': H, '__name__': 'x'}
    with contextlib.redirect_stdout(io.StringIO()): exec(s, ns)
    return ns
def line(name, ns): r = ns['rec']; print(f'{name:58}' + '  '.join('{}/{} {:.2f} v {:.2f}'.format(*r('form', 'S_headlast', ns[k])) for k in ('out', 'l8', 'proven')))
print('against S_headlast:', ' ' * 38, 'all 21 | last 8 | 13 proven')
base = run(); line('as frozen', base)
for w in (5, 15, 20): line(f'bulk: {w} tonnes a TEU', run(("est(h, 'bulk', k, early) / 10", f"est(h, 'bulk', k, early) / {w}")))
line('no currency step', run(("fx = lambda c: E[c][h] / E[c][b]", "fx = lambda c: 1.")))
line('currency only, no volumes (terminals as last half)', run(('u, v, r = units(h, early), units(b), R.loc[b]', 'u, v, r = units(b), units(b), R.loc[b]')))
line('Brazil never apart', run(('if pd.notna(r.brazil) and', 'if False and')))
line('Chiwan container terminal: no correction', run(('(1 - CCT * gone)', '1')))
import numpy as np, pandas as pd
P, M, out, y = (base[k] for k in ('P', 'M', 'out', 'y'))
print('\nmiss since 2024, five halves:', {c: round(M[c][y > 2023].mean(), 2) for c in ['form', 'F_yearago', 'F_early', 'S_last', 'S_yearago', 'S_growth', 'S_head', 'S_headlast', 'S_pyoy', 'S_pseq']})
print('since 2024: form beats each in', {c: f"{int((M.form < M[c])[y > 2023].sum())}/5" for c in ['S_last', 'S_yearago', 'S_growth', 'S_headlast', 'S_pyoy', 'S_pseq']})
k = P.S_pseq.notna(); print('all 15 halves since 2019:', {c: round(M[c][k].mean(), 2) for c in ['form', 'S_headlast', 'S_pyoy', 'S_pseq']}, 'form beats S_pseq in', int((M.form < M.S_pseq)[k].sum()))
m = (M.S_headlast - M.form)[out]; print('narrowest wins and losses (points of miss):', dict(zip(P.half[m.abs().sort_values().index[:6]], m[m.abs().sort_values().index[:6]].round(2))))
g = np.random.default_rng(1)
for s in (.005, .01, .02):
    w = [((((P.form * (1 + g.normal(0, s, len(P)))) / P.actual - 1).abs() * 100 < M.S_headlast) & out).sum() for _ in range(4000)]; print(f'{s:.1%} random error in the forecast: 15 wins or more in {np.mean(np.array(w) >= 15):.0%} of trials')
j = out & (P.half != '2018-H2') & (P.half != '2018-H1'); print('without 2018:', base['rec']('form', 'S_headlast', j))
R, units, E = base['R'], base['units'], base['E']; print('\nby region, forecast / printed (counted halves):'); rows = []
for h in P.half[out]:
    b = base['back'](h); u, v, r = units(h), units(b), R.loc[b]; ter = ('cict', 'hipg', 'lct', 'tcp', 'nph'); q = sum(v[t] for t in ter)
    f = {n: r[n] * u[n] / v[n] * E.cny[h] / E.cny[b] for n in ('prd', 'main')}; f['overseas'] = P.form[P.half == h].iloc[0] - f['prd'] - f['main']
    rows.append([h] + [f'{f[n]:.0f} / {R[n][h]:.0f}' for n in f])
print(pd.DataFrame(rows, columns=['half', 'prd', 'main', 'overseas (rest)']).to_string(index=False))
h = '2026-H2'; print('\nLIVE, side form F_early (files to November 2026, currencies to 23 December): July to December 2026 ports revenue about HK$', round(base['form'](h, 1, True, pd.Timestamp('2026-12-25'))), 'm; year ago', R.ports['2025-H2'], '; last half', R.ports['2026-H1'])
