"""Part-period flight counts for Ryanair, Wizz Air, easyJet, Lufthansa. Reads operator_daily.csv and reported figures; writes airlines_forecasts.csv, airlines_summary.csv."""
import warnings; warnings.simplefilter('ignore')
import pandas as pd, numpy as np, pathlib, re, glob, html, json
H=pathlib.Path(__file__).resolve().parent; A=H.parent/'f_airlines'
o=pd.read_csv(H/'data/operator_daily.csv',parse_dates=['day','d19','dprev'],dtype={'file':str},low_memory=False)
d19=o[o.file=='2020'][['entity','d19','n19']].dropna().drop_duplicates(['entity','d19']).rename(columns={'d19':'day','n19':'n'})
dd=pd.concat([d19[d19.day<'2020-01-01'],o[['entity','day','n']]]).drop_duplicates(['entity','day'],keep='last')
W=dd.pivot(index='day',columns='entity',values='n').sort_index(); W=W.reindex(pd.date_range('2019-01-01','2026-12-14'))
LHG=['Lufthansa Airlines','Lufthansa Group']
ents=list(W.columns)
lh=[e for e in ents if re.search(r'^Lufthansa|SWISS|Austrian|Brussels Airlines|Eurowings',e)]
G={'Ryanair':['Ryanair Group'],'Wizz Air':['Wizz Air Group'],'easyJet':[e for e in ents if 'easyJet' in e],'Lufthansa':[e for e in lh if 'Group' in e or e in lh]}
if __name__=='__main__': print(G)
# only 1 January 2019 is missing; it is left missing
W=W.interpolate(limit=3) if W.loc[:'2019-12-31'].isna().any().any() else W
S={k:W[v].sum(axis=1,min_count=len(v)) for k,v in G.items()}
def days(p): return pd.date_range(p.start_time.normalize(),p.end_time.normalize())
def flights(s,p,k=0):
    """nowcast of the period's flights with the last k days left out"""
    ds=days(p); known=ds[:len(ds)-k]; a=s.reindex(known)
    if a.isna().any(): return np.nan
    if k==0: return a.sum()
    l14=known[-14:]; g=s.reindex(l14).sum()/s.reindex(l14-pd.Timedelta(days=364)).sum()
    return a.sum()+g*s.reindex(ds[len(ds)-k:]-pd.Timedelta(days=364)).sum()
def todate(s,p,k):
    ds=days(p); n=len(ds)-k; y=days(p-(12 if p.freqstr[0]=='M' else 4))
    return s.reindex(ds[:n]).sum()/s.reindex(y[:n]).sum() if not s.reindex(ds[:n]).isna().any() else np.nan
# ---------- reported figures
def reported():
    r=pd.read_csv(A/'reported.csv'); R={}
    def ser(c,f,fr): x=r[(r.company==c)&(r.figure==f)&(r.freq==fr)]; return {pd.Period(p,freq=fr):(v,pd.Timestamp(d) if isinstance(d,str) else pd.NaT) for p,v,d in zip(x.period,x.reported_value,x.release_date)}
    ry=ser('Ryanair','guests_m','M'); P=lambda s:pd.Period(s,freq='M'); T=pd.Timestamp
    ry[P('2025-11')]=(13.8,T('2025-12-02')); ry[P('2025-07')]=(20.7,T('2025-08-05')); ry[P('2020-09')]=(5.1,T('2020-10-02')); ry[P('2020-04')]=(0.04,T('2020-05-05')); ry[P('2020-05')]=(0.07,T('2020-06-03'))
    for m,d in (('2023-07','2023-08-02'),('2023-08','2023-09-04'),('2024-10','2024-11-04')): ry[P(m)]=(ry[P(m)][0],T(d))
    ry[P('2026-11')]=(13.8,T('2026-12-02'))      # first-released values
    for m,d in (('2025-03','2025-04-02'),('2025-04','2025-05-02'),('2025-05','2025-06-04'),('2025-06','2025-07-02')): ry[P(m)]=(ry[P(m)][0],T(d))
    R['Ryanair guests']=('Ryanair','M',ry)
    ws,wp=ser('Wizz Air','seats_k','M'),ser('Wizz Air','passengers_k','M'); mo='january february march april may june july august september october november december'.split(); own={}
    for f in glob.glob(str(H/'data/investegate/wizz_*.html')):
        _,y,m,_=pathlib.Path(f).name.split('_'); t=html.unescape(re.sub(r'<[^>]+>','|',re.sub(r'<script.*?</script>|<style.*?</style>','',open(f,encoding='utf-8',errors='replace').read(),flags=re.S))); t=re.sub(r'[|\s]*\|[|\s]*',' | ',t)
        g=lambda lab: re.search(lab+r'\*{0,2} \| ([\d,]{6,}) \| ([\d,]{6,}) \|',t); c,p=g(r'Capacity \(seats\)'),g('Passengers'); dt=re.search(r'Wizz Air Holdings PLC \| (\d{1,2} \w+ 20\d\d) \|',t,flags=re.I)
        if not(c and p): continue
        own[pd.Period(f'{y}-{mo.index(m)+1:02d}',freq='M')]=([int(x.replace(',',''))/1000 for x in c.groups()],[int(x.replace(',',''))/1000 for x in p.groups()],pd.Timestamp(dt[1]))
    for q,(c,p,dt) in own.items():
        for tgt,v in ((ws,c),(wp,p)):
            tgt.setdefault(q-12,(v[1],pd.NaT))
            if pd.isna(tgt[q-12][1]) and q-12 not in own: tgt[q-12]=(v[1],(q-12).end_time.normalize()+pd.Timedelta(days=3))
    for q,(c,p,dt) in own.items(): ws[q]=(c[0],dt); wp[q]=(p[0],dt)
    ws={q:v if not pd.isna(v[1]) else (v[0],q.end_time.normalize()+pd.Timedelta(days=3)) for q,v in ws.items()}; wp={q:v if not pd.isna(v[1]) else (v[0],q.end_time.normalize()+pd.Timedelta(days=3)) for q,v in wp.items()}
    for m,d in (('2021-02','2021-03-02'),('2021-03','2021-04-06')): ws[P(m)]=(ws[P(m)][0],T(d)); wp[P(m)]=(wp[P(m)][0],T(d))
    R['Wizz seats']=('Wizz Air','M',ws); R['Wizz passengers']=('Wizz Air','M',wp)
    e=pd.read_csv(A/'easyjet_reported.csv'); e=e[e.freq=='Q']; es,ep={},{}
    for _,x in e.iterrows():
        q=pd.Period(x.period,freq='Q'); d=pd.Timestamp(x.first_release_date) if isinstance(x.first_release_date,str) else q.end_time.normalize()+pd.Timedelta(days=30); es[q]=(x.seats_thousand,d); ep[q]=(x.passengers_thousand,d)
    Q=lambda s:pd.Period(s,freq='Q')
    es[Q('2026Q3')]=(31222,T('2026-11-25')); ep[Q('2026Q3')]=(28561,T('2026-11-25')); es[Q('2022Q1')]=(14844,T('2022-04-12')); ep[Q('2022Q1')]=(11545,T('2022-04-12')); es[Q('2021Q1')]=(2062,T('2021-04-30')); ep[Q('2021Q1')]=(1228,T('2021-04-30'))
    es[Q('2023Q1')]=(17692,T('2023-05-18')); ep[Q('2023Q1')]=(15631,T('2023-05-18'))   # FY23 totals (FY24 statement) less the other three quarters; release date assumed
    R['easyJet seats']=('easyJet','Q',es); R['easyJet passengers']=('easyJet','Q',ep)
    R['Lufthansa flights']=('Lufthansa','Q',ser('Lufthansa','flights','Q')); return R
FORM=json.load(open(H/'frozen_choices.json'))['named_forms_kept_from_earlier_studies']
def forecasts(series,co,fr,rep,ks):
    s=S[co]; Y=12 if fr=='M' else 4; nd=3 if fr=='M' else 1; v=lambda q: np.float64(rep[q][0]) if q in rep else np.nan; F={}
    def f0(q):
        if q not in F: F[q]=flights(s,q,0) if s.index[0]<=q.start_time else np.nan
        return F[q]
    out=[]
    for p in sorted(rep):
        if p.start_time<pd.Timestamp('2020-01-01'): continue
        act,rel=rep[p]; a=v(p-Y); L=p-1
        if np.isnan(a) or a<=0 or act<=0: continue
        r=dict(series=series,period=str(p),release=rel,actual=act)
        pub=lambda q: q in rep and rep[q][1]<rel            # figure public before this release
        ok=pub(L)
        r['S_last']=v(L) if ok else np.nan; r['S_yearago']=a; r['S_growth']=a*v(L)/v(L-Y) if ok and v(L-Y)>0 else np.nan
        last4=[v(p-i) for i in range(1,5)]; r['S_avg4']=np.mean(last4) if ok else np.nan; r['S_avg2y']=np.mean([a,v(p-2*Y)])
        for k in ks:
            fl=flights(s,p,k); g=fl/f0(p-Y); cutoff=p.end_time.normalize()-pd.Timedelta(days=k)+pd.Timedelta(days=1)
            Ls=[p-i for i in range(1,nd+3) if pub(p-i) and rep[p-i][1]<=max(cutoff,p.start_time)][:nd]      # reported by the forecast date
            dr=[(v(q)/v(q-Y))/(f0(q)/f0(q-Y)) for q in Ls]
            dr=np.mean(dr) if dr and not np.isnan(dr).any() else np.nan
            lp=Ls[0] if Ls else None
            r[f'seasonal_{k}']=a*g*dr; r[f'growth_alone_{k}']=a*g; r[f'plain_{k}']=fl*v(lp)/f0(lp) if lp is not None else np.nan
            r[f'todate_{k}']=a*todate(s,p,k)*(dr if FORM[series]=='seasonal' else 1)
        out.append(r)
    return pd.DataFrame(out)
def score(d,col,mask,sims=('S_last','S_yearago','S_growth','S_avg4','S_avg2y')):
    x=d[mask&d[col].notna()&d.S_yearago.notna()&d.S_growth.notna()]
    if not len(x): return None
    e=lambda c:(x[c]/x.actual-1).abs()*100
    h=min((c for c in sims if x[c].notna().all()),key=lambda c:e(c).mean()); w=(e(col)<e(h)).sum()
    worst=min(((e(col)<e(c)).sum() for c in sims if x[c].notna().all()))
    return dict(n=len(x),wins=w,miss=round(e(col).mean(),2),simple=h[2:],simple_miss=round(e(h).mean(),2),fewest_wins_any_simple=worst,worst_miss=round(e(col).max(),1))
if __name__=='__main__':
    R=reported(); al,su=[],[]
    for nm,(co,fr,rep) in R.items():
        ks=[0,1,2,3,5,7,10,15,20] if fr=='M' else [0,3,7,15,30,45,61]
        d=forecasts(nm,co,fr,rep,ks); al.append(d); pe=pd.PeriodIndex(d.period,freq=fr); yr=pe.year
        fresh={'Ryanair guests':'2026-11','Wizz seats':'2026-11','Wizz passengers':'2026-11','easyJet seats':'2026Q3','easyJet passengers':'2026Q3'}.get(nm)
        hold=d.index>=len(d)-(12 if fr=='M' else 8)
        V={'all':yr>=2020,'2020-23':yr<=2023,'outside 2020-23':yr>=2024,'last 12m / 8q':hold,'2026':yr==2026}
        for k in ks:
            for form in dict.fromkeys([FORM[nm],'growth_alone','plain','seasonal','todate']):
                for vn,m in V.items():
                    s=score(d,f'{form}_{k}',np.asarray(m))
                    if s: su.append(dict(series=nm,days_left_out=k,form=form,named=form==FORM[nm],view=vn,**s))
        if fresh:
            x=d[d.period==fresh].iloc[0]; print('\nFRESH',nm,fresh,'actual',x.actual,{c:round(x[c],3) for c in d.columns if c.startswith('S_')}); print('   ',{k:round(x[f'{FORM[nm]}_{k}'],3) for k in ks})
    pd.concat(al).to_csv(H/'airlines_forecasts.csv',index=False); su=pd.DataFrame(su); su.to_csv(H/'airlines_summary.csv',index=False)
    x=su[su.named&su.view.isin(['outside 2020-23','2020-23','last 12m / 8q'])]
    for nm,g in x.groupby('series',sort=False):
        print('\n==',nm,FORM[nm])
        for k,h in g.groupby('days_left_out'): print(f'  {k:>2} left out | '+' | '.join(f"{r.view}: {r.wins}/{r.n} {r.miss} v {r.simple_miss} ({r.simple}; min {r.fewest_wins_any_simple})" for r in h.itertuples()))
