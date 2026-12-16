"""Forecasts for periods not yet reported, saved before the companies report. Same frozen formulas as analyse_airlines2.py.
Downloads today's Eurocontrol airline file once (data/live/), then writes a new dated file in live/. Run again for a later snapshot; an existing file is never overwritten.
Range = the middle of past misses: 8 in 10 past forecasts made with the same number of days missing were at least this close (2024 on)."""
import sys, os, pathlib, datetime as dt; H=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(H),str(H.parent/'f_airlines')]
import pandas as pd, numpy as np, net, source, analyse_airlines2 as B
net.LOG=H/'requests_log.csv'; net.HERE=H; now=dt.datetime.now(dt.timezone.utc); tag=now.strftime('%Y%m%d')
f=H/f'data/live/Aircraft_Operators_{tag}_{now:%H%M}.xlsx'
s,h,b=net.fetch('https://www.eurocontrol.int/Economics/Download/Aircraft_Operators.xlsx',f); assert s==200,s
t=source.tidy(source.load(f)); W=t.pivot(index='day',columns='entity',values='n'); last=W.index.max(); print('file written',h.get('Last-Modified'),'| last day counted',last.date())
for c,g in B.A.G.items():
    x=W[g].sum(axis=1,min_count=len(g)); o=B.A.S[c]; j=pd.concat([x,o],axis=1).dropna(); print(c,'days changed since the 16 December copy:',int((j.iloc[:,0]!=j.iloc[:,1]).sum()))
    n=o.reindex(pd.date_range(o.index.min(),last)); n.update(x); B.A.S[c]=n
P=[('Ryanair guests','2026-12'),('Wizz seats','2026-12'),('Wizz passengers','2026-12'),('easyJet seats','2026Q4'),('easyJet passengers','2026Q4'),('Lufthansa flights','2026Q4')]; out=[]
for nm,p in P:
    co,fr,rep=B.R[nm]; p=pd.Period(p,freq=fr); assert p not in rep; k=(p.end_time.normalize()-last).days
    old=B.build(nm,'k',k); old=old[(old.period>='2024')&old.F.notna()&old.S_growth.notna()]; e=(old.F/old.actual-1).abs()
    rep[p]=(1.0,pd.Timestamp('2099-01-01')); r=B.build(nm,'k',k).iloc[-1]; del rep[p]; q=e.quantile(.8)
    out.append(dict(saved_utc=now.strftime('%Y-%m-%d %H:%M'),file_written=h.get('Last-Modified'),last_day_counted=last.date(),figure=nm,period=str(p),days_missing=k,formula=B.A.FORM[nm],forecast=r.F,low=r.F*(1-q),high=r.F*(1+q),past_periods=len(e),past_avg_miss_pct=e.mean()*100,past_result=B.sc(old,[True]*len(old)),same_as_last=r.S_last,same_as_year_ago=r.S_yearago,same_growth=r.S_growth,same_growth3=r.S_growth3,avg4=r.S_avg4,avg2y=r.S_avg2y))
d=pd.DataFrame(out).round(3); (H/'live').mkdir(exist_ok=True); g=H/f'live/forecasts_{tag}_{now:%H%M}.csv'; assert not g.exists(); d.to_csv(g,index=False); print(g.name); print(d.drop(columns=['saved_utc','file_written']).T.to_string())
