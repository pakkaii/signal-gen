"""Second pass, after airlines_output_first_run.txt. Adds (labelled 'added after the first run'): a rule for months whose year-ago flights were
under half of 2019's level (year-on-year forms switch to the plain form; the fill uses the last 7 counted days). Scores by days left out AND by real days before the release."""
import warnings; warnings.simplefilter('ignore')
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import analyse_airlines as A, pandas as pd, numpy as np, json
from functools import lru_cache
rng=np.random.default_rng(1); LOW=True; R=A.reported()
# easyJet Jan-Mar 2023 = FY23 total less the other three quarters is added in build step if known
def nowcast(s,p,k,eps=0.0,rg=None):
    ds=A.days(p); k=max(k,0); known=ds[:len(ds)-k]
    if len(known)<7: return np.nan
    a=s.reindex(known)
    if a.isna().any(): return np.nan
    tot=a.sum()
    if k:
        l=known[-14:]; b=s.reindex(l-pd.Timedelta(days=364)).sum(); miss=s.reindex(ds[len(ds)-k:]-pd.Timedelta(days=364))
        b19=s.reindex(l-pd.Timedelta(days=364*(p.year-2019))).sum()
        if LOW and p.year>2019 and b<0.5*b19: tot+=s.reindex(known[-7:]).mean()*k
        else: tot+=s.reindex(l).sum()/b*miss.sum()
    if rg is not None: tot*=1+rg.normal(0,eps)
    return tot
def base19(s,p):
    off=p.year-2019; q=p-off*(12 if str(p.freqstr)[0]=='M' else 4); return s.reindex(A.days(q)).sum()
def build(nm,how,arg,eps=0.0,rg=None):
    co,fr,rep=R[nm]; s=A.S[co]; Y=12 if fr=='M' else 4; nd=3 if fr=='M' else 1; v=lambda q: np.float64(rep[q][0]) if q in rep else np.nan; form=A.FORM[nm]; out=[]; memo={}
    def f0(q):
        if q not in memo: memo[q]=nowcast(s,q,0)
        return memo[q]
    for p in sorted(rep):
        if p.start_time<pd.Timestamp('2020-01-01'): continue
        act,rel=rep[p]; a=v(p-Y)
        if not(a>0 and act>0): continue
        end=p.end_time.normalize()
        if how=='k': k=arg; now=end-pd.Timedelta(days=k)+pd.Timedelta(days=1)
        else: d,lag=arg; now=rel-pd.Timedelta(days=d); k=(end-(now-pd.Timedelta(days=lag))).days; 
        k=max(k,0); pub=lambda q: q in rep and rep[q][1]<=now
        r=dict(series=nm,period=str(p),release=rel,actual=act,k=k); Ls=[p-i for i in range(1,nd+3) if pub(p-i)]; L=Ls[0] if Ls else None
        n=p-1; okr=n in rep and rep[n][1]<rel       # simple forecasts may use everything out before the release: the hardest version of them
        r['S_last']=v(n) if okr else np.nan; r['S_yearago']=a; r['S_growth']=a*v(n)/v(n-Y) if okr and v(n-Y)>0 else np.nan
        r['S_avg4']=np.mean([v(p-i) for i in range(1,5)]) if okr else np.nan; r['S_avg2y']=np.mean([a,v(p-2*Y)])
        g3=[v(p-i)/v(p-i-Y) for i in (1,2,3) if v(p-i-Y)>0]; r['S_growth3']=a*np.mean(g3) if okr and len(g3)==3 else np.nan
        fl=nowcast(s,p,k,eps,rg); low=LOW and f0(p-Y)<0.5*base19(s,p)
        pl=fl*v(L)/f0(L) if L is not None else np.nan
        dr=[(v(q)/v(q-Y))/(f0(q)/f0(q-Y)) for q in Ls[:nd] if v(q-Y)>0]; dr=np.mean(dr) if dr else np.nan
        r['F']=pl if form=='plain' or low else a*fl/f0(p-Y)*(dr if form=='seasonal' else 1); r['low_base']=bool(low); out.append(r)
    return pd.DataFrame(out)
SIM=('S_last','S_yearago','S_growth','S_avg4','S_avg2y','S_growth3')
def sc(d,m):
    x=d[np.asarray(m)&d.F.notna()&d.S_growth.notna()&d.S_last.notna()]
    if not len(x): return '-'
    e=lambda c:(x[c]/x.actual-1).abs()*100; S=[c for c in SIM if x[c].notna().all()]; h=min(S,key=lambda c:e(c).mean()); fw=min((e('F')<e(c)).sum() for c in S)
    return f"{(e('F')<e(h)).sum()}/{len(x)} {e('F').mean():.2f} v {e(h).mean():.2f} ({h[2:]}, min {fw})"
def views(d):
    y=d.period.str[:4].astype(int); q='Q' in d.period.iloc[0]; n=8 if q else 12
    return {'all':y>=2020,'out 20-23':y>=2024,'recent':np.arange(len(d))>=len(d)-n}
if __name__=='__main__':
    rows=[]
    for nm,(co,fr,_) in R.items():
        print('\n==',nm,'| form',A.FORM[nm])
        for k in ([0,1,2,3,5,7,10,15,20] if fr=='M' else [0,3,7,15,30,45,61]):
            d=build(nm,'k',k); V={a:sc(d,m) for a,m in views(d).items()}; rows.append(dict(series=nm,by='days left out',at=k,**V)); print(f'  {k:>2} left out    |',' | '.join(f'{a}: {b}' for a,b in V.items()))
        for dl in ([1,2,3,5,7,10,14] if fr=='M' else [3,7,14,21,30,45,60]):
            for lag in (1,3):
                d=build(nm,'cal',(dl,lag)); V={a:sc(d,m) for a,m in views(d).items()}; rows.append(dict(series=nm,by=f'days before release, file {lag} day(s) behind',at=dl,**V))
                print(f'  {dl:>2}d before, lag{lag}|',' | '.join(f'{a}: {b}' for a,b in V.items()),'| median days missing',int(d.k.median()))
    pd.DataFrame(rows).to_csv(A.H/'airlines_by_cutoff.csv',index=False)
    print('\nNOISE (3 days left out, outside 2020-23): chance of still winning 70%')
    for nm in ('Ryanair guests','Wizz seats','Wizz passengers'):
        for eps in (0.001,0.0025,0.005,0.01):
            c=0
            for _ in range(200):
                d=build(nm,'k',3,eps,rng); x=d[(d.period>='2024')&d.S_growth.notna()]; c+=((x.F/x.actual-1).abs()<(x.S_growth/x.actual-1).abs()).mean()>=0.7
            print(nm,eps,c/200)
