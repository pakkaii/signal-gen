"""Looks added after the first score. None can change the verdict. Prints misses, scores and dates only."""
import csv, glob, os, re, statistics as st
P = [r for r in csv.DictReader(open('periods.csv', encoding='utf-8'))]
f = lambda r, k: abs(float(r[k])) if r[k] not in ('', None) else None
C = [r for r in P if r['counted'] == 'yes']
RIV = ['last_half', 'year_ago', 'year_ago_x_growth', 'avg_two_years', 'generation_revenue', 'generation_revenue_year_ago', 'generation_volume']
ge = lambda r, k: f(r, k + '_miss_pct')

print('1. the closest simple forecast in each half, picked with hindsight (unfair to us)')
w = sum(ge(r, 'MAIN') < min(ge(r, k) for k in RIV + ['guidance'] if ge(r, k) is not None) for r in C)
print(f'   won {w} of {len(C)}, last 8:', sum(ge(r, 'MAIN') < min(ge(r, k) for k in RIV if ge(r, k) is not None) for r in C[-8:]))
print('2. losses to last half:', [(r['period'], r['MAIN_miss_pct'], r['last_half_miss_pct']) for r in C if ge(r, 'MAIN') >= ge(r, 'last_half')])
print('3. lead in days: middle', st.median(int(r['lead_days']) for r in C), 'from', min(int(r['lead_days']) for r in C), 'to', max(int(r['lead_days']) for r in C))
print('4. our largest misses:', sorted(((ge(r, 'MAIN'), r['period']) for r in C), reverse=True)[:4])
print('5. miss in NZ$ million: average', round(st.mean(ge(r, 'MAIN') / 100 * float(r['reported_nzd_m']) for r in C), 1), 'largest', round(max(ge(r, 'MAIN') / 100 * float(r['reported_nzd_m']) for r in C), 1))
print('6. without the half with stand-in lines (2015H2):', end=' ')
D = [r for r in C if r['period'] != '2015H2']
print(f"{st.mean(ge(r,'MAIN') for r in D):.2f}% v {st.mean(ge(r,'last_half') for r in D):.2f}%, won {sum(ge(r,'MAIN')<ge(r,'last_half') for r in D)} of {len(D)}")
print('7. monthly reports that print an energy margin or an "Electricity Authority reported margin"')
seen = {}
for p in glob.glob('data/txt/mor_m_*.txt'):
    seen.setdefault(os.path.basename(p)[4:-4], '')
    t = open(p, encoding='utf-8', errors='replace').read()
    if len(re.sub(r'\s', '', t)) >= 1500: seen[os.path.basename(p)[4:-4]] += ' ' + t
for p in glob.glob('data/ocr/m_*_p*.txt'):
    n = re.sub(r'_p\d+$', '', os.path.basename(p)[:-4])
    seen[n] = seen.get(n, '') + ' ' + ' '.join(l.split('\t')[-1].strip() for l in open(p, encoding='utf-8', errors='replace'))
print('   reports read:', len(seen), ' no words found in:', sorted(k for k, v in seen.items() if len(v) < 1500))
for pat in ('energy margin', 'reported margin', 'ebitdaf', 'earnings guidance'):
    print(f'   "{pat}":', sorted(k for k, v in seen.items() if re.search(pat, re.sub(r'\s+', ' ', v), re.I)))
print('8. strict reading: no half counts from the first report with that page (August 2024) on')
D = [r for r in C if r['forecast_date'] < '2024-09-01']
print(f"   {len(D)} halves, {st.mean(ge(r,'MAIN') for r in D):.2f}% v last half {st.mean(ge(r,'last_half') for r in D):.2f}%, won {sum(ge(r,'MAIN')<ge(r,'last_half') for r in D)}; last 8: {sum(ge(r,'MAIN')<ge(r,'last_half') for r in D[-8:])}")
print('   average miss of the others there:', {k: round(st.mean(ge(r, k) for r in D), 2) for k in RIV})
print('   the other three (2025H2 to 2026H2): won', sum(ge(r,'MAIN')<ge(r,'last_half') for r in C if r not in D), 'of', len(C) - len(D))
