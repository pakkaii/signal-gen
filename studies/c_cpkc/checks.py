"""Checks on the first run (score.py is not edited; its output is in score_first_run.txt). Writes nothing but checks_output.txt via redirect.
1 per-quarter table; 2 lead; 3 sign of recent misses; 4 fuel-term behaviour near the 2.00 floor; 5 noise on weekly RTMs;
6 last week of the quarter left out; 7 FX share 0.4 / 0.6; 8 partial-coverage quarters scaled up; 9 merger handling (post-merger from 2024Q1 only);
10 how many quarters the result hangs on."""
import sys, pathlib, subprocess, datetime as dt
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
out = lambda x: x[~x.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
HARD = 'S_last'
pct = lambda x, c: (x[c] - x.actual) / x.actual * 100


def headline(d):
    cp, ck = d[d.basis == 'CP'], d[d.basis == 'CPKC']
    r = {}
    for name, x, fb in (('unseen_out', out(cp), None), ('unseen_all', cp, None), ('seen_out', out(ck), 'S_last'), ('last8', ck[ck.quarter >= '2024Q4'], 'S_last')):
        s = S.score(x, 'form', HARD, fallback=fb)
        r[name] = (s['wins'], s['of'], s['miss'], s['hard_miss'])
    return r


d = pd.read_csv(H / 'quarters.csv')
print('1. Per quarter (percent error; + means the forecast was too high)')
t = d[['basis', 'quarter', 'actual', 'release', 'forecast_date', 'lead_days', 'cover', 'cover_prev', 'D', 'D_prev', 'FX', 'FX_prev']].copy()
for c in ['form', 'base', 'form_nofuel', 'form_noFX', 'S_last', 'S_avg4']:
    t[c] = pct(d, c).round(2)
t['win'] = (pct(d, 'form').abs() < pct(d, 'S_last').abs()) & (d.lead_days > 0)
print(t.to_string(index=False))

print('\n2. Lead (release date minus forecast date = Ending date of the week holding the quarter end + 3 days; assumed Monday posting, see results.md)')
for b in ('CP', 'CPKC'):
    x = d[d.basis == b].lead_days
    print(f'  {b}: median {x.median():.0f} days, min {x.min()} ({d.loc[x.idxmin(), "quarter"]}), max {x.max()}')

print('\n3. Sign of misses, last 8:', ''.join('+' if v > 0 else '-' for v in pct(d[d.quarter >= '2024Q4'], 'form')),
      '| unseen CP outside 2020-23:', ''.join('+' if v > 0 else '-' for v in pct(out(d[d.basis == 'CP']), 'form')))

print('\n4. Fuel term near the 2.00 floor: term = 1 + 0.10 x ((D - 2)/(D_prev - 2) - 1)')
f = d.assign(fuel=1 + 0.10 * ((d.D - 2) / (d.D_prev - 2) - 1)).loc[:, ['basis', 'quarter', 'D', 'D_prev', 'fuel']]
print(f[(f.fuel - 1).abs() > 0.03].to_string(index=False))
print('  quarters with D_prev below 2.30:', list(f[f.D_prev < 2.3].quarter))

# reusable cached inputs for re-scoring
Wcp0, Wk0 = S.weekly_cp(), S.weekly_cpkc()


def rescore(noise=0.0, rng=None):
    S.weekly_cp = lambda: {k: (v[0] * (1 + rng.normal(0, noise)) if noise else v[0], v[1]) for k, v in Wcp0.items()}
    S.weekly_cpkc = lambda: {k: (v[0] * (1 + rng.normal(0, noise)) if noise else v[0], v[1]) for k, v in Wk0.items()}
    return S.build()[0]


base_h = headline(rescore())
print('\n5. Noise on every weekly RTM (independent, normal), 200 trials each. Baseline:', base_h)
rng = np.random.default_rng(20261219)
for nz in (0.02, 0.05, 0.10):
    res = [headline(rescore(nz, rng)) for _ in range(200)]
    uw = np.array([r['unseen_out'][0] for r in res]); l8 = np.array([r['last8'][0] for r in res])
    sm = np.mean([r['unseen_out'][2] < 0.9 * r['unseen_out'][3] for r in res])
    print(f'  {nz:.0%}: unseen outside 2020-23 wins median {np.median(uw):.0f}/15 (range {uw.min()}-{uw.max()}), >=11 in {np.mean(uw >= 11):.0%}; '
          f'miss >=10% smaller in {sm:.0%}; last 8 >=5 in {np.mean(l8 >= 5):.0%}')

print('\n6-7. Run score.py variants in a temporary copy (outputs not written for variants)')
for args in (['--drop-last-week'], ['fx=0.4'], ['fx=0.6']):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(H / 'score.py'), *args], capture_output=True, text=True, encoding='utf-8')
    lines = [l for l in r.stdout.splitlines() if l.startswith('== form') or 'UNSEEN CP outside' in l or 'last 8' in l][:3]
    print(' ', args, '|', ' | '.join(l.strip() for l in lines))

print('\n8. Quarters with partial coverage (2016Q1 lacks 1-2 Jan; 2020Q1 week 1 filled from the March 2023 file): scaled to full days')
S.weekly_cp, S.weekly_cpkc = (lambda: Wcp0), (lambda: Wk0)
q0 = S.quarterly
def qscaled(W):
    return {q: (v[0] / v[1] if v[1] > 0 else v[0], v[1], v[2]) for q, v in q0(W).items()}
S.quarterly = qscaled
print('  scaled:', headline(S.build()[0]))
S.quarterly = q0

print('\n9. Merger handling: post-merger scored from 2024Q1 only (q-1 = 2023Q4):', end=' ')
ck = d[(d.basis == 'CPKC') & (d.quarter >= '2024Q1')]
s = S.score(ck, 'form', HARD, fallback='S_last'); print(f"{s['wins']}/{s['of']}, miss {s['miss']}% v {s['hard_miss']}%")

print('\n10. What the unseen result hangs on (outside 2020-23, against S_last):')
u = out(d[d.basis == 'CP']).copy()
u['margin'] = (pct(u, 'S_last').abs() - pct(u, 'form').abs()).round(2)
print(u[['quarter', 'margin', 'lead_days']].sort_values('margin').to_string(index=False))
print('  wins needed for 70% of 15: 11; the form has 10 (11 if 2018Q3, pre-announced by the company on 4 Oct 2018, is counted).')
