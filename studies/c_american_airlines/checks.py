"""Side checks after the one scoring run (score.py is not edited; its functions are re-used). Nothing here chooses a form."""
import io, contextlib, pandas as pd, numpy as np, pathlib
src = (pathlib.Path(__file__).resolve().parent / 'score.py').read_text(encoding='utf8').replace("P.round(4).to_csv(H / 'periods.csv', index=False); ", '')
g = {'__file__': __file__}
with contextlib.redirect_stdout(io.StringIO()): exec(src, g)
P, I, G, D, A, REL, gd = (g[k] for k in ['P', 'I', 'G', 'D', 'A', 'REL', 'gd']); ms = g['ms']; miss = g['miss']; o = P[P.out]
def rec(d, f='form', s='bar'):
    a, b = miss(d, f), miss(d, s); return f'{(a < b).sum()}/{len(d)}  {a.mean():.2f} v {b.mean():.2f}'
print('1 margin (bar miss - our miss, points), outside 2020-23:'); m = (miss(o, 'bar') - miss(o, 'form')).round(2)
print('  ', dict(zip(o.q, m))); print('   wins by under 0.5 pt:', ((m > 0) & (m < .5)).sum(), ' losses by under 0.5 pt:', ((m <= 0) & (m > -.5)).sum())
print('2 guidance only / no-guidance quarters, outside:', rec(o[o.S_guid.notna()]), '|', rec(o[o.S_guid.isna()]))
print('3 without 2018Q3 and 2019Q4 (guidance seen only in search excerpts):', rec(o[~o.q.isin(['2018Q3', '2019Q4'])]))
s = ((P.form - P.actual) / P.actual * 100).round(2); print('4 signed miss: outside mean', round(s[P.out].mean(), 2), ' too high', (s[P.out] > 0).sum(), 'of', P.out.sum(), '| last 8 mean', round(s[P.last8].mean(), 2), 'too high', (s[P.last8] > 0).sum())
print('5 without 2026 (price spike):', rec(o[~o.q.str.startswith('2026')]), '| 2018-19:', rec(o[o.q < '2020']), '| 2024-26:', rec(o[o.q > '2023Q4']))
sp = pd.Series({q: A[q] - g['qavg'](I, q) for q in A}); print('6 American minus industry, cents a gallon: 2018-19 %.1f to %.1f | 2024-26 %.1f to %.1f; mean yearly:' % (*[100*x for x in (sp[:'2019Q4'].min(), sp[:'2019Q4'].max(), sp['2024Q1':].min(), sp['2024Q1':].max())],), (sp.groupby(sp.index.year).mean() * 100).round(1).to_dict())
e3 = pd.Series({q: (I[ms(q)[1]] + D[ms(q)[2]] - D[ms(q)[1]] - I[ms(q)[2]]) / I[ms(q)[2]] * 100 for q in A})
print('7 month-3 estimate from diesel v industry actual: mean abs error %.1f%% (outside), worst' % e3[[q for q in e3.index if not 2020 <= q.year <= 2023]].abs().mean(), e3.abs().nlargest(4).round(1).to_dict())
r = np.random.default_rng(1); w = []
for _ in range(500):
    f = o.form * (1 + r.normal(0, .005, len(o))); w.append(((f - o.actual).abs() < (o.bar - o.actual).abs()).sum())
print('8 noise 0.5% on the forecast: wins of 18, 5th/50th/95th pct', np.percentile(w, [5, 50, 95]))
print('9 guidance before each win by age: days from guidance to forecast date, outside:', dict(zip(o.q[o.S_guid.notna()], [(pd.Timestamp(a) - pd.Timestamp(b)).days for a, b in zip(o.fd[o.S_guid.notna()], o.guid_date[o.S_guid.notna()])])))
gal = 1.1; print('10 size: average miss outside = %.1f cents a gallon (bar %.1f); on about 1.1bn gallons a quarter = $%.0fm v $%.0fm' % tuple(100 * x for x in ((o.form - o.actual).abs().mean(), (o.bar - o.actual).abs().mean(), gal * 10 * (o.form - o.actual).abs().mean(), gal * 10 * (o.bar - o.actual).abs().mean())))
lu = pd.to_numeric(P.lead_to_update, errors='coerce'); print('11 days to American\'s own post-quarter update, when one was found:', lu.dropna().astype(int).tolist(), 'last such quarter', P.q[lu.notna()].iloc[-1])
