"""Checks of the tests table: which rows do not add up, how much later files revise months, sums against the group and digest totals. Prints no half-year totals."""
import pathlib, pandas as pd
D = pathlib.Path(__file__).resolve().parent / 'data'
def ld(f): return pd.read_csv(f, dtype={'YR_MTH': str}, encoding='utf-8-sig')
d = ld(D / 'csv/table52.csv'); n = d[d.NO_TEST_CONDUCT.notna()]; b = n[(n.NO_PASS_TEST + n.NO_FAIL_TEST - n.NO_TEST_CONDUCT) != 0]
print('rows that do not add up, by type (all centres):', b.TEST_TYPE.value_counts().to_dict())
c = d[d.TEST_TYPE.str.contains('Combined Tests')]; print(c[(c.YR_MTH == '201506') & (c.TEST_CENTRE_CODE == 'HKSM')].drop(columns='YR_MTH').to_string())
p = n[n.NO_TEST_PLAN - n.NO_TEST_CONDUCT - n.NO_DID_NOT_ATTEND - n.NO_TEST_NOT_CONDUCT != 0]; print('planned - conducted - absent - cancelled not zero:', len(p), 'of', len(n))
k = ['YR_MTH', 'TEST_CENTRE_CODE', 'TEST_TYPE']; T = d[d.TEST_CENTRE_CODE.isin(['HKSM', 'NKTDS'])].set_index(k).NO_TEST_CONDUCT.dropna()
for f in sorted((D / 'versions').glob('*.csv')):
    v = ld(f).set_index(k).NO_TEST_CONDUCT.dropna(); j = pd.concat([v, T], axis=1, keys=['v', 't']).dropna(); x = j[j.v != j.t]; 
    if len(x): print(f.stem, 'rows later changed', len(x), 'months', sorted(set(x.index.get_level_values(0)))[:8], 'sum of changes', (x.t - x.v).abs().sum())
print('checked revisions')
w = d.pivot_table(index=k[:2], columns='TEST_TYPE', values=['NO_PASS_TEST', 'NO_FAIL_TEST', 'NO_TEST_CONDUCT'], aggfunc='sum')
for t in ('Private Car Combined Tests', 'Light Goods Vehicle Combined Tests'):
    g = w['NO_PASS_TEST'][t] + w['NO_FAIL_TEST'][t] + w['NO_PASS_TEST'][t + '>Part B'] + w['NO_PASS_TEST'][t + '>Part C'] - w['NO_TEST_CONDUCT'][t]; print(t, 'both passed + failed + one part passed = conducted in', int((g == 0).sum()), 'of', int(g.notna().sum()))
