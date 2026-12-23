"""Mexican airports: aeronautical revenue of OMA, GAP and ASUR's Mexican airports. Form: frozen_choices.json. Simple forecasts and misses from studies/trio_score.py.
Run: score.py (to 2026Q3) or score.py 2026Q4 (the February 2027 re-score, written to out_2026Q4/)."""
import io, pathlib, re, sys, zipfile
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import trio_score as T
END = sys.argv[1] if len(sys.argv) > 1 else '2026Q3'; OUT = H if END == '2026Q3' else H / f'out_{END}'; OUT.mkdir(exist_ok=True)
R = pd.read_csv(H / 'reported.csv'); k = R.company == 'gap'
R.loc[k, 'aero_revenue_mxn_m'] = R[k].note.str.extract(r'implied_mexico=([\d.]+)')[0].astype(float)      # GAP prints only a total with Jamaica: Mexico from the printed yearly changes
N = pd.read_csv(H / 'passengers.csv')
Z = sorted((H / 'data').glob('eurofxref-hist*.zip'))[-1]                  # newest copy of the ECB's daily rates
E = pd.read_csv(io.BytesIO(zipfile.ZipFile(Z).read('eurofxref-hist.csv')), na_values='N/A'); E.index = pd.to_datetime(E.Date)
X = (E.MXN / E.USD).dropna(); assert X.index.max() >= pd.Period(END, 'Q').end_time.normalize() - pd.Timedelta(days=4), 'exchange rates stop before the quarter ends: download a new file'; X = X.groupby(X.index.to_period('Q')).mean()
FD = {}                                                                   # dates of the traffic reports
for l in open(H / 'data/gap_dates.txt', encoding='utf-8'):
    m = re.match(r"(\d{4}) (\d\d) \['/images/files/(\d\d)_(\d\d)_(\d{2,4})_", l)
    if m: FD['gap', str(pd.Period(f'{m[1]}-{m[2]}', 'M').asfreq('Q'))] = pd.Timestamp(int(m[5]) if len(m[5]) == 4 else 2000 + int(m[5]), int(m[4]), int(m[3]))
import glob, html
for f in glob.glob(str(H / 'data/oma_l*.html')):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '|', open(f, encoding='utf-8', errors='replace').read())))
    for d, m in re.findall(r'\|\s*(\d{1,2} [A-Z][a-z]+ 20\d\d)\s*\|[| ]*[^|]*?((?:March|June|September|December) 20\d\d)[^|]*\|', t):
        d, q = pd.Timestamp(d), str(pd.Period(pd.Timestamp('1 ' + m), 'M').asfreq('Q'))
        if 0 < (d - pd.Period(q, 'Q').end_time).days < 20: FD['oma', q] = max(d, FD.get(('oma', q), d))   # the later one if posted twice
S = ['S_last', 'S_yearago', 'S_growth', 'S_avg2y']; A = []
for c in ('oma', 'gap', 'asur'):
    r = R[R.company == c].copy(); r.index = pd.PeriodIndex(r.quarter, freq='Q'); p = N[N.company == c].copy(); p.index = pd.PeriodIndex(p.quarter, freq='Q')
    rd = pd.to_datetime(r.results_date); rev = r.aero_revenue_mxn_m; pax = p.total_k; per = rev / pax
    for q in pd.period_range('2022Q2', END, freq='Q'):
        fd = FD.get((c, str(q))); default = fd is None; fd = fd or (q.end_time.normalize() + pd.Timedelta(days=7))
        def val(j): return np.nan if j not in rev.index or (j.year > 2021 and rd[j] > fd) else rev[j]
        F = lambda j: X[j] / X[j - 4]; s = p.international_k[q] / pax[q]
        base = val(q - 4) * pax[q] / pax[q - 4] * (val(q - 1) / pax[q - 1]) / (val(q - 5) / pax[q - 5])
        A.append(dict(company=c, quarter=str(q), results_date=rd[q], forecast_date=fd, date_assumed=default, actual=rev[q], form=base * (1 + s * (F(q) / F(q - 1) - 1)), no_dollar=base, last_quarter_x_pax=val(q - 1) * pax[q] / pax[q - 1],
                      yearago_x_pax=val(q - 4) * pax[q] / pax[q - 4], S_guid=np.nan, **T.simple(val, q)))
A = pd.DataFrame(A); gaps = A[A[['actual', 'form', 'results_date', *S]].isna().any(axis=1) & (A.quarter >= '2024')]   # added after the review: a blank must never count as a quarter
assert gaps.empty, 'missing figures, nothing scored: ' + gaps[['company', 'quarter']].to_string(index=False)
o = A[A.quarter >= '2024']; hm = {s: round(T.miss(o.dropna(subset=S), s).mean(), 2) for s in S}; HARD = min(hm, key=hm.get)
print('hardest simple forecast, all three companies, 2024 on:', HARD, hm); print('traffic report date assumed (7th):', A[A.date_assumed].groupby('company').size().to_dict())
A['lead'] = (A.results_date - A.forecast_date).dt.days; O = []
for v, d in (('2024 on', o), ('2022-23', A[A.quarter < '2024']), ('last 8', A[A.quarter >= str(pd.Period(END, 'Q') - 7)])):
    for c in ('oma', 'gap', 'asur', 'pooled'):
        e = d if c == 'pooled' else d[d.company == c]; line = f'{v:9}{c:8}'
        for f in ('form', 'no_dollar', 'last_quarter_x_pax', 'yearago_x_pax'):
            x = e.dropna(subset=[f, HARD]); a, b = T.miss(x, f), T.miss(x, HARD); w = int(((a < b) & (A.lead[x.index] > 0)).sum()); O.append([v, c, f, w, len(x), a.mean(), b.mean()]); line += f'  {f[:12]} {w}/{len(x)} {a.mean():.2f} v {b.mean():.2f}'
        print(line)
    print()
for c in ('oma', 'gap', 'asur'):                                            # the usual bar, per company
    g = {(v, f): (w, n, a, b) for v, k_, f, w, n, a, b in O if k_ == c}; w, n, a, b = g['2024 on', 'form']; w8, _, a8, b8 = g['last 8', 'form']
    v = 'too few quarters' if n < 12 else 'meets every bar' if w / n >= .7 and w8 >= 5 and a < b and a8 < b8 else 'caution' if a <= .9 * b and w / n >= .5 else 'skip'
    print(f'BAR {c}: {w}/{n} = {w / n:.0%}, last 8 {w8}/8, miss {a:.2f} v {b:.2f} -> {v}')
for s in S: x = o.dropna(subset=['form', s]); print('form against', s, {c: f"{int((T.miss(g, 'form') < T.miss(g, s)).sum())}/{len(g)}" for c, g in x.groupby('company')})
t = A[['company', 'quarter', 'lead', 'actual', 'form', HARD]].copy()
for c in ('form', HARD, ): t[c + ' %'] = (A[c] / A.actual - 1) * 100
print(t.round(2).to_string(index=False)); A.to_csv(OUT / 'periods.csv', index=False, float_format='%.6g'); pd.DataFrame(O, columns='view company forecast wins of miss rival'.split()).to_csv(OUT / 'scores.csv', index=False, float_format='%.4g')
