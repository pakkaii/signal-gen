"""figures_us.csv (SEC company facts) + figures_russel.csv (Quartr) -> figures.csv, the file score.py reads. Marks the periods seen before the rules were frozen. Prints stock days only."""
import pandas as pd
A = pd.concat([pd.read_csv('figures_us.csv', dtype={'source': str}), pd.read_csv('figures_russel.csv')], ignore_index=True)
A['seen'] = (A.firm.eq('coffee_holding') & A.period.isin(['2019-04', '2019-07'])).astype(int)
A = A['firm period months revenue cost inventory released seen source'.split()].sort_values(['firm', 'period']); assert not A.duplicated(['firm', 'period']).any() and A.drop(columns='inventory').notna().all(axis=None); print("stock missing:", A[A.inventory.isna()][["firm","period"]].values.tolist())
A.to_csv('figures.csv', index=False); A['days'] = A.inventory / A.cost * 30.4 * A.months
print(A.groupby('firm').agg(first=('period', 'min'), last=('period', 'max'), n=('period', 'size'), days=('days', 'mean'), low=('days', 'min'), high=('days', 'max'), seen=('seen', 'sum')).round(0))
