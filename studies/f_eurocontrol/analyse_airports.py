"""Airport operators on Eurocontrol's DAILY airport file (next-day publication). Named form: seasonal, fixed in frozen_choices.json.
Passengers: studies/f_airports/panel.csv, extended with Eurostat (fetched 16 Dec 2026) and Fraport's own monthly file."""
import warnings; warnings.simplefilter('ignore')
import pandas as pd, numpy as np, json, pathlib
H=pathlib.Path(__file__).resolve().parent; AP=H.parent/'f_airports'
a=pd.read_csv(H/'data/airport_daily.csv',parse_dates=['day'],dtype={'file':str},low_memory=False)
KEY={'athens':['Athens'],'fraport':['Frankfurt'],'vienna':['Vienna'],'zurich':['Zurich'],'copenhagen':['Copenhagen'],'adp':['Paris/Charles','Paris Charles','Paris/Orly','Paris Orly'],'aena':['Madrid','Barcelona','Malaga','Palma']}
old=pd.read_csv(AP/'flights_daily.csv',parse_dates=['date']); S={}; agree={}
om=pd.read_csv(AP/'airports_map.csv')
for o,ks in KEY.items():
    x=a[a.entity.map(lambda e:any(e.startswith(k) for k in ks))]; n=x.groupby('day').entity.nunique(); s=x.groupby('day').n.sum(min_count=1)
    q=old[old.operator==o].set_index('date').flights
    if o=='aena':
        fr=pd.concat([pd.read_csv(f,usecols=['FLT_DATE','APT_ICAO','FLT_TOT_1']) for f in sorted((AP/'data/eurocontrol').glob('airport_traffic_*.csv'))]); fr=fr[fr.APT_ICAO.isin(['LEMD','LEBL','LEMG','LEPA'])]; q=fr.groupby(pd.to_datetime(fr.FLT_DATE.str[:10])).FLT_TOT_1.sum()
    full=len(ks) if o in('aena',) else (2 if o=='adp' else 1)
    s=s[n>=full]; j=pd.concat([s,q],axis=1,keys=['live','old']).dropna(); agree[o]=((j.live/j.old-1).abs()*100).mean().round(2),len(j),str(s.index.min())[:10]
    g=pd.concat([q[q.index<s.index.min()]*(j.live.sum()/j.old.sum()),s]); S[o]=g.reindex(pd.date_range(g.index.min(),'2026-12-14'))
P=pd.read_csv(AP/'panel.csv',parse_dates=['release_date']); pax={o:{pd.Period(r.month,'M'):float(r.passengers) for r in g.itertuples()} for o,g in P.groupby('operator')}
rel={o:{pd.Period(r.month,'M'):(r.release_date,not r.release_estimated) for r in g.itertuples()} for o,g in P.groupby('operator')}
LAG={"athens":6,"aena":12,"fraport":13,"vienna":15,"zurich":10,"copenhagen":4,"adp":16}; new={}
E=json.load(open(H/'data/airports/eurostat_2026b.json')); AI=E['dimension']['rep_airp']['category']['index']; TI=E['dimension']['time']['category']['index']; nt=len(TI); ev={}
for ak,i in AI.items():
    for t,j in TI.items():
        v=E['value'].get(str(i*nt+j)); 
        if v is not None: ev.setdefault(ak[3:],{})[pd.Period(t,'M')]=v
MP={'athens':['LGAV'],'vienna':['LOWW'],'zurich':['LSZH'],'copenhagen':['EKCH'],'adp':['LFPG','LFPO']}
for o,cs in MP.items():
    for m in sorted(set.intersection(*[set(ev.get(c,{})) for c in cs])):
        if m not in pax[o]: pax[o][m]=sum(ev[c][m] for c in cs); new.setdefault(o,[]).append(str(m))
try:
    for sh,s in pd.read_excel(H/'data/airports/fraport_fra_monthly_2026.xlsx',sheet_name=None,header=None).items():
        if 'cum' in sh.lower(): continue
        hr=next(i for i in range(len(s)) if 'January' in [str(x).strip() for x in s.iloc[i]]); c={str(v).strip():j for j,v in enumerate(s.iloc[hr])}; i=next(i for i in range(len(s)) if str(s.iat[i,0]).strip().startswith('Passengers'))
        for k in (i,i+1):
            for mi in range(1,13):
                mn=pd.Timestamp(2026,mi,1).month_name(); v=pd.to_numeric(s.iat[k,c[mn]],errors='coerce') if mn in c else np.nan; m=pd.Period(year=int(s.iat[k,1]),month=mi,freq='M')
                if pd.notna(v) and v>0 and m not in pax['fraport']: pax['fraport'][m]=float(v); new.setdefault('fraport',[]).append(str(m))
except Exception as e: print('fraport parse',repr(e))
for o in pax:
    for m in pax[o]:
        if m not in rel[o]: rel[o][m]=(m.end_time.normalize()+pd.Timedelta(days=LAG[o]),False)
D=lambda p: pd.date_range(p.start_time.normalize(),p.end_time.normalize())
def fc(s,p,k):
    ds=D(p); kn=ds[:len(ds)-k]; t=s.reindex(kn)
    if len(kn)<7 or t.isna().any(): return np.nan
    if not k: return t.sum()
    l=kn[-14:]; y=pd.Timedelta(days=364); b=s.reindex(l-y).sum(); b19=s.reindex(l-pd.Timedelta(days=364*(p.year-2019))).sum() if p.year>2019 else b
    if b<0.5*b19: return t.sum()+s.reindex(kn[-7:]).mean()*k
    return t.sum()+s.reindex(l).sum()/b*s.reindex(ds[len(ds)-k:]-y).sum()
def run(o,how,arg):
    s=S[o]; v=lambda q: pax[o].get(q,np.nan); memo={}; out=[]
    def f0(q):
        if q not in memo: memo[q]=fc(s,q,0)
        return memo[q]
    for p in sorted(pax[o]):
        if p.year<2017: continue
        R,dated=rel[o][p]; end=p.end_time.normalize()
        if how=='k': k=arg; now=end-pd.Timedelta(days=k-1)
        else: now=R-pd.Timedelta(days=arg); k=max(0,(end-(now-pd.Timedelta(days=1))).days)
        A=v(p-12)
        if not A>0: continue
        r=dict(operator=o,period=str(p),actual=v(p),dated=dated,k=k); ok=(p-1) in rel[o] and rel[o][p-1][0]<R
        g=[v(p-i)/v(p-i-12) for i in (1,2,3)]
        r.update(S_last=v(p-1) if ok else np.nan,S_yearago=A,S_growth=A*g[0] if ok else np.nan,S_growth3=A*np.mean(g) if ok else np.nan,S_avg4=np.mean([v(p-i) for i in range(1,5)]) if ok else np.nan,S_avg2y=np.mean([A,v(p-24)]))
        L=[q for q in (p-i for i in range(1,7)) if q in rel[o] and rel[o][q][0]<=now and not np.isnan(v(q))][:3]
        dr=np.mean([(v(q)/v(q-12))/(f0(q)/f0(q-12)) for q in L]) if L else np.nan
        fl=fc(s,p,k); low=A<0.5*v(pd.Period(year=2019,month=p.month,freq='M')) if p.year>2019 else False
        r['F']=fl*v(L[0])/f0(L[0]) if low and L else A*fl/f0(p-12)*dr; out.append(r)
    return pd.DataFrame(out)
SIM=['S_last','S_yearago','S_growth','S_growth3','S_avg4','S_avg2y']
def sc(d,m):
    x=d[np.asarray(m)&d.F.notna()&d[SIM].notna().all(axis=1)]
    if not len(x): return '-'
    e=lambda c:(x[c]/x.actual-1).abs()*100; h=min(SIM,key=lambda c:e(c).mean()); fw=min((e('F')<e(c)).sum() for c in SIM)
    return f"{(e('F')<e(h)).sum()}/{len(x)} {e('F').mean():.2f} v {e(h).mean():.2f} ({h[2:]}, min {fw})"
if __name__=='__main__':
    print('daily file v yearly performance file: mean % difference, days compared, first day'); print(agree); print('months added since the November test:',new); al=[]
    for o in KEY:
        print('\n==',o,'last month',max(pax[o]))
        for how,arg in [('k',0),('k',1),('k',2),('k',3),('k',5),('k',7),('k',10),('k',15),('cal',1),('cal',3),('cal',5),('cal',7),('cal',10)]:
            d=run(o,how,arg); y=d.period.str[:4].astype(int); n=len(d)
            if (how,arg) in (('k',3),('cal',3)): al.append(d.assign(cutoff=f'{how}{arg}'))
            lab=f'{arg:>2} days left out' if how=='k' else f'{arg:>2} days before release'
            print(f"  {lab:22} all: {sc(d,y>=2017)} | out 20-23: {sc(d,(y<2020)|(y>2023))} | 2024 on: {sc(d,y>2023)} | last 12: {sc(d,np.arange(n)>=n-12)} | since Nov test: {sc(d,d.period.isin(new.get(o,[])))}")
    pd.concat(al).to_csv(H/'airports_forecasts.csv',index=False)
