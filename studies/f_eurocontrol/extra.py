"""Periods never scored before this study (the November test scored only a short history), and the sign of recent misses. Cut-off: 3 days left out."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import analyse_airlines2 as B, pandas as pd, numpy as np
f=pd.read_csv(B.A.A/'forecasts.csv') if (B.A.A/'forecasts.csv').exists() else None
seen=None
if f is not None: print(f.columns.tolist()[:25])
for nm in B.R:
    d=B.build(nm,'k',3); d['new']=True
    if f is not None:
        co=nm.split()[0]; g=f[f.series.str.contains(co,regex=False)&f.series.str.contains(nm.split()[-1],regex=False)&f.series.str.contains('operator')&f.forecast.notna()&~f.forecaster.str.startswith('simple')]
        d['new']=~d.period.isin(g.period.astype(str))
    x=d[d.F.notna()]; y=x.period.str[:4].astype(int)
    print(f"{nm:18} never scored before: {B.sc(d,d.new)} | of which outside 2020-23: {B.sc(d,d.new&(d.period>='2024'))} | 2022-23 only: {B.sc(d,(d.period>='2022')&(d.period<'2024'))}")
    e=((x.F/x.actual-1)*100).tail(8).round(2).tolist(); print('   last 8 signed misses %',e,'| newest:',x.tail(1)[['period','actual','F','S_yearago','S_growth']].round(2).values.tolist())
print('\nWithout the low-base rule added after the first run (3 days left out, all periods | outside 2020-23)')
B.LOW=False
for nm in B.R:
    d=B.build(nm,'k',3).replace([np.inf,-np.inf],np.nan); print(nm,B.sc(d,d.period>='2020'),'|',B.sc(d,d.period>='2024'))
