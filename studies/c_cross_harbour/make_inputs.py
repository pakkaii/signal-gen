"""Builds revenue.csv, tests.csv, licences.csv, months_used.csv by the rules in frozen_choices.json. Prints checks only, no totals."""
import calendar, csv, datetime as dt, json, pathlib
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
# motoring school revenue from customers, HK$ thousand, first printed: June half (interim) and year (annual)
HALF = {2012: 101667, 2013: 104312, 2014: 144776, 2015: 150310, 2016: 174494, 2017: 187015, 2018: 210503, 2019: 214129, 2020: 217080, 2021: 243941, 2022: 240248, 2023: 320574, 2024: 379908, 2025: 373807, 2026: 365761}
YEAR = {2012: 236185, 2013: 245991, 2014: 282616, 2015: 324968, 2016: 348540, 2017: 398084, 2018: 431448, 2019: 454729, 2020: 474490, 2021: 537787, 2022: 556888, 2023: 670465, 2024: 781269, 2025: 759518}
docs = sorted((i['date'], i['title'], i['link']) for i in json.load(open(D / 'index.json', encoding='utf-8')) if i['kind'] == 'results'); rd = {}
for d, t, link in docs: rd.setdefault(d, link)                      # the June 2013 document was filed twice on one day
rows = []
for y in range(2012, 2027):
    a = [d for d in rd if d.startswith(f'{y}-08')]; assert len(a) == 1; rows.append([f'{y}H1', a[0], HALF[y], 'interim', rd[a[0]]])
    if y in YEAR: b = [d for d in rd if d.startswith(f'{y + 1}-03')]; assert len(b) == 1; rows.append([f'{y}H2', b[0], YEAR[y] - HALF[y], f'year {YEAR[y]} less June half', rd[b[0]]])
R = pd.DataFrame(rows, columns=['half', 'results_date', 'actual', 'how', 'document']); R.to_csv(H / 'revenue.csv', index=False); print(len(R), 'half-years')
W = {}
for car in ('Private Car', 'Light Goods Vehicle'):
    for c in ('Partial Test', 'Gradual Course'):
        for p in 'BC': W[f'{car} {c}>Part {p}'] = 1
    W[f'{car} Combined Tests'] = 2
W |= {'Goods Vehicle>Medium': 2, 'Articulated Vehicle': 2, 'Private/Public Bus': 2, 'Private/Public Light Bus': 2} | {f'{m}>Part {p}': .4 for m in ('Motor Cycle', 'Motor Tricycle') for p in 'BC'}
SKIP = {'Part A>Computer Written Test'} | {f'{c} Combined Tests>Part {p}' for c in ('Private Car', 'Light Goods Vehicle') for p in 'BC'}
def load(path):
    d = pd.read_csv(path, dtype={'YR_MTH': str}, encoding='utf-8-sig'); d.columns = [c.strip() for c in d.columns]
    assert not d.duplicated(['YR_MTH', 'TEST_CENTRE_CODE', 'TEST_TYPE']).any()
    d = d[d.TEST_CENTRE_CODE.isin(['HKSM', 'NKTDS'])]; new = set(d.TEST_TYPE) - set(W) - SKIP; assert not new, new
    assert d[d.TEST_TYPE.str.contains('Combined Tests>')].NO_TEST_CONDUCT.isna().all()
    d = d[d.TEST_TYPE.isin(W)]; assert d.NO_TEST_CONDUCT.notna().all()
    bad = d[(d.NO_PASS_TEST + d.NO_FAIL_TEST - d.NO_TEST_CONDUCT).abs() > 0]; n = d.groupby('YR_MTH').TEST_TYPE.nunique()
    print(path.name, d.YR_MTH.min(), d.YR_MTH.max(), 'months', d.YR_MTH.nunique(), '| pass + fail differs from conducted in', len(bad), 'rows, largest', (bad.NO_PASS_TEST + bad.NO_FAIL_TEST - bad.NO_TEST_CONDUCT).abs().max(), '| test types per month', sorted(set(n)))
    g = d.assign(parts=d.NO_TEST_CONDUCT * d.TEST_TYPE.map(W)).groupby('YR_MTH').agg(parts=('parts', 'sum'), units=('NO_TEST_CONDUCT', 'sum')); return g
ts = json.load(open(D / 'archive_versions.json'))['timestamps']; day = lambda t: dt.date(int(t[:4]), int(t[4:6]), int(t[6:8]))
V = {'today': load(D / 'csv/table52.csv')} | {f.stem: load(f) for f in sorted((D / 'versions').glob('*.csv'))}
used = {}; M = []
for h, d in zip(R.half, R.results_date):
    y, k = int(h[:4]), int(h[5]); d = dt.date.fromisoformat(d)
    if y < 2014: continue
    want = [f'{y}{m:02}' for m in (range(5, 0, -1) if k == 1 else range(12, 6, -1))]
    def assumed(m): e = dt.date(int(m[:4]), int(m[4:]), calendar.monthrange(int(m[:4]), int(m[4:]))[1]); return e + dt.timedelta(62)
    if d < dt.date(2020, 1, 1): vin = 'today'; m = next(m for m in want if assumed(m) < d); pub = assumed(m); used['today'] = V['today']; how = 'assumed 62 days'
    else:
        last = max(t for t in ts if day(t) < d); vin = last; m = want[0]; nxt = ts[ts.index(last) + 1]; X = V[last].copy()
        if m in X.index:
            first = min(t for t in V if t != 'today' and m in V[t].index); before = ts[ts.index(first) - 1]; assert before in V and m not in V[before].index, (h, first, before)
            gap = (day(first) - day(before)).days; pub = min(assumed(m), day(first)) if gap > 45 else day(first); how = f'capture {first}' if gap <= 45 else 'assumed 62 days (archive gap)'
        else:
            assert (day(nxt) - day(last)).days > 45 and assumed(m) < d, h; vin = last + '+'; X.loc[m] = V[nxt].loc[m]; pub = assumed(m); how = f'assumed 62 days (archive gap); month from {nxt}'
        used[vin] = X
    M.append([h, vin, m, pub, how, (d - pub).days])
M = pd.DataFrame(M, columns=['half', 'vintage', 'last_month', 'public', 'how', 'lead_days']); M.to_csv(H / 'months_used.csv', index=False); print(M.to_string())
pd.concat([g.assign(vintage=v) for v, g in used.items()]).reset_index(names='month')[['vintage', 'month', 'parts', 'units']].to_csv(H / 'tests.csv', index=False, float_format='%.1f')
L = pd.read_csv(D / 'csv/table51f.csv', dtype={'YR_MTH': str}, encoding='utf-8-sig'); L = L[L.ITEM == "Learner's Driving Licence"]; assert not L.YR_MTH.duplicated().any()
L.rename(columns={'YR_MTH': 'month', 'NO_NEW_ISSUE': 'new'})[['month', 'new']].sort_values('month').to_csv(H / 'licences.csv', index=False); print('licence months', len(L), L.NO_NEW_ISSUE.isna().sum(), 'blank')
