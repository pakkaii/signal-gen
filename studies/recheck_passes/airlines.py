"""Recheck of Ryanair monthly guests and Wizz Air monthly seats (see RULES.md, lists/ryanair.md, lists/wizz_air.md). Offline.
Reads the files and functions of f_eurocontrol and changes nothing there. Run from the project root: .venv/Scripts/python -X utf8 studies/recheck_passes/airlines.py"""
import sys, pathlib; sys.dont_write_bytecode=True
H=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(H),str(H.parent/'f_eurocontrol')]
import numpy as np, pandas as pd, datetime as dt, itertools, analyse_airlines2 as B, grading_sk_air as G
from dateutil.easter import easter
KD=3; REC={'Ryanair guests':('29/35 0.58 v 2.14','10/12 0.36 v 1.38','70/79 7.30 v 19.43'),'Wizz seats':('30/35 0.63 v 3.17','11/12 0.56 v 3.44','82/82 1.89 v 38.72')}
per=lambda s: pd.Period(s,freq='M')
# ---------- calendar: days, share of days in the Easter fortnight, share of days that are Friday to Monday
def cal(p):
    d=B.A.days(p); e=pd.Timestamp(easter(p.year)); w=pd.date_range(e-pd.Timedelta(days=8),e+pd.Timedelta(days=5)); return len(d),d.isin(w).mean(),d.dayofweek.isin([4,5,6,0]).mean()
C={p:cal(p) for p in pd.period_range('2010-01','2027-01',freq='M')}
def factor(p,bE,bW): n,e,w=C[p]; return n*np.exp(bE*e+bW*w)
ry=B.R['Ryanair guests'][2]; bad=set(pd.period_range('2020-03','2022-12',freq='M'))
def learn(release,cols):
    """size of the Easter (and weekday) effect from Ryanair's own months out before `release`: change in yearly growth, day-adjusted, on the change in the calendar"""
    X,y=[],[]
    for p in ry:
        q=[p,p-12,p-1,p-13]
        if any(x not in ry or x in bad or ry[x][1]>=release for x in q): continue
        f=lambda i: (C[q[0]][i]-C[q[1]][i])-(C[q[2]][i]-C[q[3]][i]); g=lambda x: np.log(ry[x][0]/C[x][0])
        X.append([f(i) for i in cols]); y.append(g(q[0])-g(q[1])-g(q[2])+g(q[3]))
    b=np.linalg.lstsq(np.array(X),np.array(y),rcond=None)[0]; return dict(zip(cols,b)),len(y)
def rivals(rep,p,bE=0.,bW=0.,flat=False):
    """the six named forecasts and three new ones, on figures with the calendar taken out; flat = no calendar step at all"""
    f=(lambda x:1.0) if flat else (lambda x:factor(x,bE,bW)); v=lambda x: rep[x][0]/f(x) if x in rep else np.nan
    a,a2,l=v(p-12),v(p-24),v(p-1); g=l/v(p-13); m4=np.mean([v(p-i) for i in range(1,5)])
    o={'same as last month':l,'same as a year ago':a,"last month's yearly growth again":a*g,'average of last four months':m4,'average of the last two years':(a+a2)/2,
       "average growth of last three months":a*np.mean([v(p-i)/v(p-i-12) for i in (1,2,3)]),
       'year ago x growth of last four months together':a*m4/np.mean([v(p-i-12) for i in range(1,5)]),
       'last month x usual change into this month (two years)':l*np.mean([a/v(p-13),a2/v(p-25)]),"year ago x half of last month's growth":a*(1+(g-1)/2)}
    return {k:x*f(p) for k,x in o.items()}
STEPS=['plain','days','days, Easter','days, Easter, weekdays']
def fill(s,p,how):
    """flights with the last three days left out: 'flat' = last year's same weekdays as they were, 'scale' = counted days scaled up"""
    d=B.A.days(p); kn=d[:-KD]; t=s.reindex(kn).sum(min_count=len(kn)); return t*len(d)/len(kn) if how=='scale' else t+s.reindex(d[-KD:]-pd.Timedelta(days=364)).sum()
def forms(nm):
    co,_,rep=B.R[nm]; s=B.A.S[co]; f0=lambda q:B.nowcast(s,q,0); v=lambda q:rep[q][0]; out={}
    ma=B.build(nm,'k',KD); ma.index=pd.PeriodIndex(ma.period,freq='M')
    fdec=v(per('2023-12'))/f0(per('2023-12'))
    for p in ma.index:
        end=p.end_time.normalize(); now=end-pd.Timedelta(days=KD-1); Ls=[p-i for i in range(1,6) if p-i in rep and rep[p-i][1]<=now]; L=Ls[0]; a=v(p-12)      # the study's own cut-off
        fl=B.nowcast(s,p,KD); g=fl/f0(p-12); d=lambda q:(v(q)/v(q-12))/(f0(q)/f0(q-12)); ds=[d(q) for q in Ls[:3] if q-12 in rep]; d3=np.mean(ds) if ds else np.nan
        y=B.A.days(p-12); n=len(B.A.days(p))-KD; td=s.reindex(B.A.days(p)[:n]).sum()/s.reindex(y[:n]).sum(); ff,fs=fill(s,p,'flat'),fill(s,p,'scale'); r=v(L)/f0(L)
        out[p]={'ryan formula':a*g*d3,'growth alone':a*g,'plain':fl*r,'last drift':a*g*(ds[0] if ds else np.nan),'flat seasonal':a*ff/f0(p-12)*d3,'flat plain':ff*r,'scale plain':fs*r,'same dates':a*td,'same dates x drift':a*td*d3,'frozen':fl*fdec}
    return ma,pd.DataFrame(out).T
SH={'Ryanair guests':{'B1 no change in guests per flight (year ago x flight growth)':'growth alone','B2 no season (flights x last month\'s guests per flight)':'plain',"B3 last month's change only, no averaging":'last drift','B4 fill-in without the last 14 days\' growth':'flat seasonal','B5 no fill-in (same dates), change in guests per flight kept':'same dates x drift','B6 no fill-in, no change (year ago x growth on same dates)':'same dates'},
    'Wizz seats':{'B1 year-ago seats per flight (year ago x flight growth)':'growth alone','B2 seats per flight of December 2023, never changed':'frozen','B3 fill-in without the last 14 days\' growth':'flat plain','B4 counted days scaled up, no year-ago weekdays':'scale plain','B5 no fill-in (year ago x growth on same dates)':'same dates'}}
INFO={'Ryanair guests':{},'Wizz seats':{'for information: the longer Ryanair formula':'ryan formula'}}
for nm in ('Ryanair guests','Wizz seats'):
    print('\n'+'='*30,nm,'='*30); rep=B.R[nm][2]; ma,fo=forms(nm); m=B.views(ma); s_=[B.sc(ma,m[k]) for k in ('out 20-23','recent','all')]
    print('REPRODUCTION (2024 on; last 12; all since 2020)'); [print('  got',x,'| recorded',r) for x,r in zip(s_,REC[nm])]
    assert all(x.startswith(r) for x,r in zip(s_,REC[nm]))
    chk=fo['ryan formula' if nm.startswith('Ry') else 'plain']; i=ma.index>=per('2024-01'); print('  largest gap between the study\'s forecasts and this script\'s own, 2024 on:',f"{(chk[i]/ma.F[i]-1).abs().max():.1e}")
    x=ma[i&ma.F.notna()]; act=x.actual; D={'MAIN':x.F}; D.update({k:fo[c].reindex(x.index) for k,c in {**SH[nm],**INFO[nm]}.items()}); A_=[]; coef=[]
    R={}
    for p in x.index:
        rel=rep[p][1]; e1,n1=learn(rel,[1]); e2,_=learn(rel,[1,2]); coef.append((e1[1],e2[1],e2[2],n1))
        for st,(kw) in zip(STEPS,[dict(flat=True),{},dict(bE=e1[1]),dict(bE=e2[1],bW=e2[2])]):
            for k,z in rivals(rep,p,**kw).items(): R.setdefault(f'{k} [{st}]',{})[p]=z
    pub=[rep[p-1][1]<rep[p][1] for p in x.index]; assert all(pub)
    A_=list(R); D.update({k:pd.Series(z) for k,z in R.items()}); E=pd.DataFrame({k:(z/act-1).abs()*100 for k,z in D.items()}); Bn=list(SH[nm])
    c0=np.array(coef); print(f"  Easter effect learned (whole month inside the fortnight v none): {np.exp(c0[0,0])-1:+.0%} first month, {np.exp(c0[-1,0])-1:+.0%} last month, from {c0[0,3]:.0f} to {c0[-1,3]:.0f} past months; with weekdays: Easter {np.exp(c0[-1,1])-1:+.0%}, Friday to Monday {np.exp(c0[-1,2])-1:+.0%}")
    hA=G.table(E,'MAIN',A_,'GRADE A, against every forecast without the signal, percent'); hB=G.table(E,'MAIN',Bn,'GRADE B, against its own shorter forms, percent')
    if INFO[nm]: G.table(E,'MAIN',list(INFO[nm]),'FOR INFORMATION')
    bs=G.hardest(E,Bn); G.table(E,bs,A_,f'BEST SHORTER FORM ({bs}) against every forecast without the signal')
    print(f'\nEVERY SHORTER FORM against the hardest without the signal ({hA}, {E[hA].mean():.2f})')
    for k in ['MAIN']+Bn: print(f"  {k:62s} {E[k].mean():5.2f}  won {(E[k]<E[hA]).sum()}/{len(E)}, last 8 {(E[k]<E[hA])[-8:].sum()}  {G.grade(E[k].values,E[hA].values)}")
    print('\nBY WINDOW, hardest rival picked again in each'); n=len(E); W={'all counted (2024 on)':np.arange(n)>=0,'last 8':np.arange(n)>=n-8,'last 12':np.arange(n)>=n-12,'without the last 12':np.arange(n)<n-12}
    G.views(E,'MAIN',{'A, main against no signal':('MAIN',A_),'B, main against shorter forms':('MAIN',Bn),'best shorter form against no signal':(bs,A_)},W)
    print('\nHARDER CHECK, not graded: Easter and weekday sizes chosen afterwards to suit each forecast best'); best=[]
    grid=list(itertools.product(np.arange(-.2,1.01,.05),np.arange(-1,1.6,.25))); T={g:{} for g in grid}
    for g in grid:
        z=pd.DataFrame({p:rivals(rep,p,*g) for p in x.index}).T; T[g]=((z.div(act,axis=0)-1).abs()*100)
    for k in T[grid[0]].columns: g=min(grid,key=lambda g:T[g][k].mean()); best.append((T[g][k].mean(),k,g))
    for mi,k,g in sorted(best,key=lambda t:t[0])[:4]: e=T[g][k].values; a=E.MAIN.values; print(f"  {k:55s} {mi:.2f} (Easter {np.exp(g[0])-1:+.0%}, Friday to Monday {np.exp(g[1])-1:+.0%}); main won {(a<e).sum()}/{n}, last 8 {(a[-8:]<e[-8:]).sum()}, last 12 {(a[-12:]<e[-12:]).sum()}: {G.grade(a,e)}")
    print('\nONE MONTH LEFT OUT'); G.leave_one_out(E,'MAIN',A_,'grade A'); G.leave_one_out(E,'MAIN',Bn,'grade B'); G.leave_one_out(E,bs,A_,f'{bs} against no signal')
    print(f"\nRedrawn histories in which the main formula has the smaller miss: against {hA}: {G.resample(E,'MAIN',hA):.0%}; against {hB}: {G.resample(E,'MAIN',hB):.0%}")
    B.LOW=False; no=B.build(nm,'k',KD).replace([np.inf,-np.inf],np.nan); print('\nWithout the special rule for thin months: all since 2020',B.sc(no,no.period>='2020'),'| 2024 on',B.sc(no,no.period>='2024')); B.LOW=True
    # added after the scores: the whole month counted, as when the file is up to date (no fill-in, so its steps drop out)
    w=B.build(nm,'k',0); w.index=pd.PeriodIndex(w.period,freq='M'); w=w.loc[x.index]; s=B.A.S[B.R[nm][0]]; f0=lambda q:B.nowcast(s,q,0); v=lambda q:rep[q][0]
    Z=pd.DataFrame({'main':w.F,'year ago x flight growth':[v(q-12)*f0(q)/f0(q-12) for q in x.index],"flights x last month's figure per flight":[f0(q)*v(q-1)/f0(q-1) for q in x.index]},index=x.index); Z=(Z.div(act,axis=0)-1).abs()*100
    print('\nWHOLE MONTH COUNTED, added after the scores'); [print(f"  {k:45s} {Z[k].mean():.2f}; main won {(Z.main<Z[k]).sum()}/{n}, last 8 {(Z.main<Z[k])[-8:].sum()}; against {hA}: won {(Z[k]<E[hA]).sum()}/{n}, last 8 {(Z[k]<E[hA])[-8:].sum()}") for k in Z]
    if nm.startswith('Ry'):
        y=ma[ma.F.notna()&ma.S_growth.notna()&ma.S_last.notna()]; g1=fo['growth alone'].reindex(y.index).where(~y.low_base,y.F); e=lambda z:((z/y.actual-1).abs()*100)
        print(f"  all since 2020, three days left out, special rule kept: year ago x flight growth {e(g1).mean():.2f}, main {e(y.F).mean():.2f}, main won {(e(y.F)<e(g1)).sum()} and tied {(e(y.F)==e(g1)).sum()} of {len(y)}")
    print('\nMONTH BY MONTH, signed miss in percent'); print(pd.DataFrame({k:(D[k]/act-1)*100 for k in ['MAIN',hB,hA]}).assign(actual=act).round(2).to_string())
