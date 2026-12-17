"""Gaps, and months whose figure in the next year's release differs from the first one."""
import pandas as pd
d=pd.read_csv('reported.csv')
for c in d.company.unique():
    m=d[d.company==c].set_index('period'); al=pd.period_range('2020-01','2026-11',freq='M').astype(str); print(c,len(m),'no own report:',[p for p in al if p not in m.index])
    for p,r in m.iterrows():
        q=str(pd.Period(p,freq='M')-12); e=0.006 if c=='Finnair' and r.printed_change and abs(r.printed_change)>300 else 0.0021
        if q in m.index and abs(m.passengers_k[q]/r.year_ago_k-1)>e: print('  differs',q,m.passengers_k[q],'next year implies',r.year_ago_k,'change printed',r.printed_change)
