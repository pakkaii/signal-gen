"""Checks after the first score. Nothing here changes the verdict. Totals only; period-by-period output goes to data/."""
import io, contextlib, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()): import score as S
import numpy as np, pandas as pd
P, E, c, judge, say = S.P, S.E, S.c, S.judge, S.say
print('Counted periods:'); print(P[c].groupby('firm').agg(first=('period', 'min'), last=('period', 'max'), n=('period', 'size'), days=('D', 'mean'), shortest_lead=('lead', 'min'), middle_lead=('lead', 'median')).round(0).to_string())
low = [f for f, v in P[c].groupby('firm').D.mean().items() if v <= 60]; print('members at 60 stock days or less on average (rule 8):', low or 'none')
if low: say('without them', judge(c & ~P.firm.isin(low))[0])
g = P.firm[c]; a, b = (P.main - P.avg_year)[c] * 100, (P.actual - P.avg_year)[c] * 100
print('\nDoes the clock add to the plain average of the last year (same base)?')
T = pd.DataFrame(dict(size=a.abs().groupby(g).mean(), moved=b.abs().groupby(g).mean(), link=pd.concat([a, b], axis=1).groupby(g).corr().iloc[0::2, 1].droplevel(1), slope=(a * b).groupby(g).sum() / (a * a).groupby(g).sum(), right_side=(np.sign(a) == np.sign(b)).groupby(g).mean(), clock=E.main[c].groupby(g).mean(), average=E.avg_year[c].groupby(g).mean())); T['story'] = S.M.story; print(T.round(2).to_string())
d = (E.main - E.avg_year)[c]; pool = d.groupby(g).mean().mean(); print(f'pool: clock less average of the last year {pool:+.3f} points; won {(d < 0).mean():.0%}')
r = np.random.default_rng(7); q = P.forecast[c].dt.to_period('Q'); piv = pd.DataFrame(dict(d=d, f=g, q=q)); qs = q.unique(); BS = []
for _ in range(2000):
    w = pd.Series(r.choice(qs, len(qs))).value_counts(); x = piv.assign(w=piv.q.map(w).fillna(0)); x = x[x.w > 0]; BS.append(((x.d * x.w).groupby(x.f).sum() / x.w.groupby(x.f).sum()).mean())
print('  range over 2,000 redraws of whole quarters (5% to 95%):', np.round(np.percentile(BS, [5, 95]), 3))
print('\nThe largest single period for and against:'); dd = pd.DataFrame(dict(f=g, d=d)); i, j = d.idxmin(), d.idxmax()
for k in (i, j): print('  ', P.firm[k], 'period in', P.period[k][:4], f'{d[k]:+.1f} points');  say('   without it', judge(c & (P.index != k))[0])
wy = P.period.str[:4]
for y in sorted(wy[c].unique()): say('without ' + y, judge(c & (wy != y))[0])
print('\nNoise test: the same formula with each story\'s price path moved in time by 1 to 10 years (whole years, wrapped round), 300 draws'); real = S.PR.copy(); base = {k: v for k, v in S.CL.items()}; res = []
idx = [(k, P.firm[k], P.period[k], P.D[k]) for k in P.index[c]]; cols = {f'{S.M.price[f]}_{S.M.currency[f]}' for f in S.Q}
def run():
    S.series.cache_clear(); S.CL.clear(); e = {}
    for k, f, p, D in idx: e[k] = abs(S.clockform(f, p, S.bases(f, p, 'year'), D) - P.actual[k]) * 100
    return pd.Series(e).groupby(g).mean().mean()
us = E.main[c].groupby(g).mean().mean(); n = len(real); stories = S.M.price.unique()
for t in range(1, 11):
    X = real.copy()
    for col in cols: v = real[col].dropna(); X.loc[v.index, col] = np.roll(v.values, 12 * t)
    S.PR = X; res.append(run())
print(f'  real prices {us:.3f}; moved by 1..10 years:', np.round(res, 3), f'; {sum(x <= us for x in res)} of 10 as good or better')
S.PR = real; S.series.cache_clear(); S.CL.clear()
print('\nLive forecasts (gross margin, %):'); X = real.copy(); last = X.index[-1]
for k in range(1, 3): X.loc[last + k] = X.loc[last]
S.PR = X; S.series.cache_clear(); S.CL.clear()
for f in S.Q:
    l = S.Q[f].index[-1]; p = str(pd.Period(l, 'M') + S.step(f))
    if l < '2026': print(f'  {f}: last figures {l}, no forecast'); continue
    D = S.days(f, l); v = S.clockform(f, p, S.bases(f, p, 'year'), D); av = np.mean([S.m(f, i) for i in S.bases(f, p, 'year')])
    print(f'  {f}: period ending {p}, clock {100 * v:.1f}, average of the last year {100 * av:.1f}, last period {100 * S.m(f, l):.1f}, stock days {D:.0f}, prices known to {last}' if S.M.periods_per_year[f] == 4 else f'  {f}: period ending {p}, clock {100 * v:.1f} (its past margins are kept local), prices known to {last}')
