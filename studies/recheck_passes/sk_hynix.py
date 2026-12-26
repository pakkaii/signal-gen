"""Recheck of SK hynix (see RULES.md, lists/sk_hynix.md). Offline; reads files of f_korea_exporters only.
Run from the project root: .venv/Scripts/python -X utf8 studies/recheck_passes/sk_hynix.py"""
import sys, pathlib; sys.dont_write_bytecode=True
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H)); K=H.parent/'f_korea_exporters'
import numpy as np, pandas as pd, grading_sk_air as G
# ---------- inputs
c=pd.read_csv(K/'customs_monthly.csv',dtype={'month':str}); c.index=pd.PeriodIndex([m[:4]+'-'+m[4:] for m in c.month],freq='M')
r_=pd.read_csv(K/'skhynix_reported.csv').set_index('period_end'); idx=pd.PeriodIndex(r_.index,freq='Q')
full=pd.period_range(idx.min(),idx.max(),freq='Q'); v=r_.value_krw_bn.copy(); v.index=idx; v=v.reindex(full)
def Q(s,months=3,how='sum'):
    o={}
    for q in full:
        e=q.asfreq('M','end'); x=s.reindex([e-2,e-1,e][:months]); o[q]=(x.sum() if how=='sum' else x.mean()) if x.notna().all() else np.nan
    return pd.Series(o)
# the counted score used the Bank of Korea export index alone (what was in print); the first test used customs dollars up to 2025
won,usd=c.semis_index*c.fx,c.semis_index; prior=v.shift(4)
late=pd.Series([q>=pd.Period('2024Q3') for q in full],index=full)      # from here the third month was out before the results
def form(s,months,ratio=True):
    """revenue a year ago x growth of the export months used x change in the ratio (ratio from whole quarters, long since out)"""
    k=v/Q(s,3); g=Q(s,months)/Q(s,months).shift(4); return prior*g*(k.shift(1)/k.shift(4) if ratio else 1)
def mix(f): return f(3).where(late,f(2))
k3=v/Q(won,3)
F={'MAIN':mix(lambda m:form(won,m)),
 'B1 no ratio update (year ago x won export growth)':mix(lambda m:form(won,m,False)),
 'B2 no won conversion (dollar exports)':mix(lambda m:form(usd,m)),
 'B3 neither (year ago x dollar export growth)':mix(lambda m:form(usd,m,False)),
 'B4 first two months in every quarter':form(won,2),
 'B5 first month in every quarter':form(won,1),
 'B6 two months scaled up, no comparison with a year ago':mix(lambda m:Q(won,m)*3/m*k3.shift(1)),
 'B7 ratio of Oct-Dec 2016, never changed':mix(lambda m:Q(won,m)*3/m*k3[pd.Period('2016Q4')])}
info={"for information: customs dollars to 2025, then the index":mix(lambda m:form(c.semis_krw_bn,m)),'for information: all three months in every quarter':form(won,3)}
B=[k for k in F if k!='MAIN']
# ---------- forecasts without the signal
fx=Q(c.fx,3,'mean'); one=pd.Series(1.0,index=full); days=pd.Series([(q.end_time.normalize()-q.start_time.normalize()).days+1 for q in full],index=full,dtype=float)
P={'plain':one,'won-dollar rate':fx,'chip prices':Q(c[['xpx_dram','xpx_flash']].mean(axis=1),3,'mean')*fx,'DRAM prices':Q(c.xpx_dram,3,'mean')*fx}
R={}
for n,p in {**P,'days':days}.items():
    u=v/p                                                             # take the step out of past revenue, forecast, put this quarter's back
    R[f'year ago [{n}]']=u.shift(4)*p; R[f'last quarter [{n}]']=u.shift(1)*p
    if n=='days': continue
    R[f'last yearly growth again [{n}]']=u.shift(4)*u.shift(1)/u.shift(5)*p; R[f"last quarter's change again [{n}]"]=u.shift(1)**2/u.shift(2)*p
    R[f'halfway: year ago and last quarter [{n}]']=(u.shift(4)+u.shift(1))/2*p; R[f'average of last four [{n}]']=u.shift(1).rolling(4).mean()*p
named=[k for k in R if '[plain]' in k and not k.startswith(('halfway','average'))]
# Micron, shown apart: its quarter that ends about a month earlier
m=pd.read_csv(K/'micron_reported.csv',parse_dates=['end','filed']); M=pd.Series(np.nan,index=full); mf=pd.Series(pd.NaT,index=full)
for q in full:
    e=q.end_time.normalize(); x=m[(m.end>=e-pd.Timedelta(days=45))&(m.end<=e-pd.Timedelta(days=15))]
    if len(x): M[q]=x.revenue_usd_m.iloc[-1]; mf[q]=x.filed.iloc[-1]
u=v/(M*fx); Mi={"year ago x Micron's growth":u.shift(4)*M*fx,"last quarter x Micron's change":u.shift(1)*M*fx}
# ---------- the counted quarters
D=pd.DataFrame({'actual':v,**F,**info,**R,**Mi}); rows=(D.index>=pd.Period('2017Q1'))&(D.index!=pd.Period('2022Q1'))
cnt=D[rows&~D.index.year.isin([2020,2021,2022,2023])]; E=cnt.drop(columns='actual').sub(cnt.actual,axis=0).abs(); pct=E.div(cnt.actual,axis=0)*100
old=G.hardest(E,named); L=E.iloc[-8:]
print('REPRODUCTION'); print(f"  source check, 25 December: won {(E.MAIN<E[old]).sum()}/{len(E)}, miss {E.MAIN.mean():.0f} v {E[old].mean():.0f} ({old}); last 8: {(L.MAIN<L[old]).sum()} | recorded 22/23, 1,223 v 3,180, 8")
assert (int((E.MAIN<E[old]).sum()),len(E),round(E.MAIN.mean()),round(E[old].mean()),int((L.MAIN<L[old]).sum()))==(22,23,1223,3180,8)
f=pd.read_csv(K/'forecasts.csv'); f=f[f.company=='skhynix'].dropna(subset=['actual','simple']); s=[x for x in f.columns if x.startswith('solo')][0]
a,b=(f[s]-f.actual).abs(),(f.simple-f.actual).abs(); y=f.period_end.str[:4].astype(int); o=~y.between(2020,2023)
print(f"  first test, points of growth: won {(a<b).sum()}/{len(f)}, {a.mean():.1f} v {b.mean():.1f}; outside 2020-23 {(a<b)[o].sum()}/{o.sum()}, {a[o].mean():.1f} v {b[o].mean():.1f}; last 8 {(a<b)[-8:].sum()} | recorded 30/38, 9.4 v 28.3; 19/23, 8.9 v 32.4; 7")
chk=(((1+form(c.semis_krw_bn,3)/prior-1)-1)*100).reindex(pd.PeriodIndex(f.period_end,freq='Q')); print(f"  largest gap between that file and the formula rebuilt here: {np.nanmax(np.abs(chk.values-f[s].values)):.2f} points")
ex={k:f'({pct[k].mean():.1f}%)' for k in E}
print(f"\nMain formula's miss in percent: {pct.MAIN.mean():.1f}%. Percentages after each grade are the rival's own miss.")
hA=G.table(E,'MAIN',list(R),'GRADE A, against every forecast without the signal, KRW bn',ex,dec=0)
hB=G.table(E,'MAIN',B,'GRADE B, against its own shorter forms, KRW bn',ex,dec=0)
G.table(E,'MAIN',list(Mi)+list(info),'SHOWN APART: Micron, and the version with months that were not out',ex,dec=0)
print('  Micron filings later than 3 days before SK hynix reported:',int((pd.to_datetime(r_.release_date).set_axis(idx).reindex(cnt.index)-mf.reindex(cnt.index)).dt.days.lt(3).sum()),'of',len(cnt),'| missing:',int(mf.reindex(cnt.index).isna().sum()))
bs=G.hardest(E,B); G.table(E,bs,list(R),f'BEST SHORTER FORM ({bs}) against every forecast without the signal',ex,dec=0)
print('\nEVERY SHORTER FORM against the hardest forecast without the signal ('+hA+f', {E[hA].mean():.0f})')
for k in ['MAIN']+B+list(info): print(f"  {k:62s} {E[k].mean():6.0f}  won {(E[k]<E[hA]).sum()}/{len(E)}, last 8 {(E[k]<E[hA])[-8:].sum()}  {G.grade(E[k].values,E[hA].values)}")
# added after the scores: the same rival held to the export months the main formula had (two until April-June 2024)
print('\nTIMING CHECK, added after the scores: price rivals using only the months the export formula used')
for n,ser in (('DRAM prices',c.xpx_dram*c.fx),('chip prices',c[['xpx_dram','xpx_flash']].mean(axis=1)*c.fx)):
    z=(v.shift(1)*Q(ser,3,'mean').where(late,Q(ser,2,'mean'))/Q(ser,3,'mean').shift(1)).reindex(cnt.index); w=(z-cnt.actual).abs()
    print(f"  last quarter [{n}], two months then three: {w.mean():.0f}; main won {(E.MAIN<w).sum()}/{len(E)}, last 8 {(E.MAIN<w)[-8:].sum()}: {G.grade(E.MAIN.values,w.values)}")
print('\nBY WINDOW, hardest rival picked again in each'); W={'all counted':slice(None),'last 8':cnt.index>=cnt.index[-8],'2024 on':cnt.index.year>=2024,'2017 to 2019':cnt.index.year<2020}; W['all counted']=cnt.index.year>0
pairs={'A, main against no signal':('MAIN',list(R)),'B, main against shorter forms':('MAIN',B),'best shorter form against no signal':(bs,list(R)),"main against Micron":('MAIN',list(Mi))}
G.views(E,'MAIN',pairs,W,0); print('  the same in percent of revenue'); G.views(pct,'MAIN',pairs,W,1)
print('\nIN PERCENT OF REVENUE instead of won (check, not the grade)'); G.table(pct,'MAIN',list(R)+list(Mi),'no signal, and Micron',dec=1); G.table(pct,'MAIN',B,'shorter forms',dec=1)
print('\nONE QUARTER LEFT OUT'); G.leave_one_out(E,'MAIN',list(R),'grade A'); G.leave_one_out(E,'MAIN',B,'grade B'); G.leave_one_out(E,bs,list(R),f'{bs} against no signal'); G.leave_one_out(E,'MAIN',list(R)+list(Mi),'grade A if Micron counted')
print(f"\nRedrawn histories in which the main formula has the smaller miss: against {hA}: {G.resample(E,'MAIN',hA):.0%}; against {hB}: {G.resample(E,'MAIN',hB):.0%}")
print('\nQUARTER BY QUARTER, signed miss in percent'); sh=['MAIN',hB,hA]+list(Mi); t=(cnt[sh].div(cnt.actual,axis=0)-1)*100; t.insert(0,'actual',cnt.actual); print(t.round(1).to_string())
