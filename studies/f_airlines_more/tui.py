"""TUI quarterly tour-operator customers against TUI Group flights. Flight growth is always taken inside one file (that file's own previous-year column),
because the live file groups TUI differently. Figures in thousands from TUI's own results releases. Derived: Jan-Mar 2022 and 2023 (nine months less the other
two quarters), July-Sept 2024, 2025, 2026 (year total, rounded to 0.1m, less three quarters); Jan-Mar 2024 and Apr-Jun 2024 are
the midpoints allowed by what was public at the time (2.8m, +14%; 5.8m, +4%). July-Sept 2022 and 2023 are printed to 0.1m only. All July-Sept figures are good to about 0.7%.
Neither form was fixed for TUI before scoring, so both are shown. Jan-Mar 2026: the file on 10 Mar 2026 grouped TUI differently, so that quarter is not reproducible as of its date."""
import pandas as pd, numpy as np, pathlib
H=pathlib.Path(__file__).resolve().parent; Q=lambda s:pd.Period(s,freq='Q')
C={'2021Q4':2255,'2022Q1':1891,'2022Q2':5069,'2022Q3':7600,'2022Q4':3303,'2023Q1':2440,'2023Q2':5514,'2023Q3':7800,'2023Q4':3514,'2024Q1':2782,'2024Q2':5735,'2024Q3':20300-3514-2782-5735,'2024Q4':3727,'2025Q1':2650,'2025Q2':5866,'2025Q3':20200-3727-2650-5866,'2025Q4':3667,'2026Q1':2636,'2026Q2':5488,'2026Q3':19400-3667-2636-5488}
C={Q(k):v for k,v in C.items()}
o=pd.read_csv(H.parent/'f_eurocontrol/data/operator_daily.csv',dtype={'file':str},parse_dates=['day','dprev'],low_memory=False); t=o[(o.entity=='TUI Group')&(o.day>='2021-10-01')].copy(); t['file']=t.file.replace('live','2026'); t=t[t.day.dt.year.astype(str)==t.file].set_index('day')
def g(q):          # growth over the same weekdays a year earlier, same file
    x=t[q.start_time:q.end_time.normalize()]; return x.n.sum()/x.nprev.sum() if len(x)>85 and x.nprev.notna().all() else np.nan
G={q:g(q) for q in C}; R=[]
for q in C:
    if q-4 not in C: continue
    d=(C[q-1]/C[q-5])/G[q-1] if q-5 in C else np.nan
    R.append(dict(q=str(q),customers=C[q],actual_growth=C[q]/C[q-4]-1,flight_growth=G[q]-1,seasonal=C[q-4]*G[q]*d,growth_alone=C[q-4]*G[q],S_yearago=C[q-4],S_growth=C[q-4]*C[q-1]/C[q-5] if q-5 in C else np.nan,S_last=C[q-1],S_avg4=np.mean([C[q-i] for i in (1,2,3,4)]),S_avg2y=np.mean([C[q-4],C[q-8]]) if q-8 in C else np.nan,
        **{f'S_growth{n}':C[q-4]*np.mean([C[q-i]/C[q-i-4] for i in range(1,n+1)]) if all(q-i-4 in C for i in range(1,n+1)) else np.nan for n in (3,4)}))
d=pd.DataFrame(R); e=lambda c:(d[c]/d.customers-1).abs()*100
F=['seasonal','growth_alone']; B=[c for c in d if c.startswith('S_')]
for c in F+B: d['miss_'+c]=e(c).round(2)
d.to_csv(H/'tui_quarters.csv',index=False); x=d[d.q>='2024']; print(x[['q','customers']+['miss_'+c for c in F+B]].round(2).to_string()); print('quarters outside 2020-23:',len(x)); print(x.filter(like='miss').mean().round(2).to_string())
for f in F: print(f,'| wins:',{b:int((x['miss_'+f]<x['miss_'+b]).sum()) for b in B},'of',len(x),'(quarters with each simple forecast:',{b:int(x[b].notna().sum()) for b in B},')')
