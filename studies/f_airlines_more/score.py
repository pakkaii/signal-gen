"""Scores Norwegian, Finnair, Icelandair monthly passengers with the code of f_eurocontrol/analyse_airlines2.py, unchanged. Choices: frozen_choices.json."""
import sys,pathlib,warnings; warnings.simplefilter('ignore'); H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'f_eurocontrol'))
import analyse_airlines2 as B, pandas as pd, numpy as np
A=B.A; G={'Norwegian':'Norwegian Group','Finnair':'Finnair','Icelandair':'Icelandair Group'}
r=pd.read_csv(H/'reported.csv'); B.R.clear()
for c,e in G.items():
    A.S[c]=A.W[e] if e in A.W else None; x=r[r.company==c]; rep={}
    for p,y in zip(x.period,x.year_ago_k):               # months with no release of their own: the year-ago column of the next year's release
        if not y>0: continue
        q=pd.Period(p,freq='M')-12; rep[q]=(y,q.end_time.normalize()+pd.Timedelta(days=8))
    for p,v,d in zip(x.period,x.passengers_k,x.release_date): q=pd.Period(p,freq='M'); rep[q]=(v,pd.Timestamp(d) if isinstance(d,str) else q.end_time.normalize()+pd.Timedelta(days=7))
    if c=='Icelandair':            # read by eye from the first releases (tables that are pictures, or printed with points), with the dates on the company's own news list
        for p,v,d in (('2023-09',416.072,None),('2023-10',364.376,None),('2023-12',263.616,None),('2024-01',225.168,None),('2024-02',234.243,None),('2024-03',297.552,None),('2024-09',457.845,'2024-10-07'),('2024-10',408.694,'2024-11-06'),('2024-12',312.186,'2025-01-06'),
                      ('2025-01',None,'2025-02-06'),('2025-02',None,'2025-03-06'),('2025-03',None,'2025-04-07'),('2025-04',None,'2025-05-06'),('2025-07',None,'2025-08-06')):
            q=pd.Period(p,freq='M'); old=rep.get(q,(None,None)); assert v is None or old[0] is None or abs(old[0]/v-1)<0.003,(p,v,old)
            rep[q]=(v or old[0],pd.Timestamp(d) if d else q.end_time.normalize()+pd.Timedelta(days=7))
    B.R[c]=(c,'M',rep); A.FORM[c]='seasonal'
if __name__=='__main__':
    rows=[]
    for c in B.R:
        print('\n==',c,'| months',len(B.R[c][2]))
        for form in ('seasonal','growth_alone','plain'):
            A.FORM[c]=form
            for how,arg,lab in [('cal',(1,3),'day before release, file 3 days behind'),('cal',(1,1),'day before release, file 1 day behind'),('k',0,'0 left out'),('k',1,'1 left out'),('k',3,'3 left out'),('k',5,'5 left out'),('k',7,'7 left out'),('k',10,'10 left out'),('k',15,'15 left out'),('k',20,'20 left out')]:
                if form!='seasonal' and lab!='3 left out': continue
                d=B.build(c,how,arg); d=d[d.period>='2025-04'] if c=='Icelandair' else d; V={a:B.sc(d,m) for a,m in B.views(d).items()}; rows.append(dict(series=c,form=form,at=lab,**V)); print(f'{form:12} {lab:40}',' | '.join(f'{a}: {b}' for a,b in V.items()),'| median missing',int(d.k.median()))
                if form=='seasonal' and lab=='3 left out': d.to_csv(H/f'forecasts_{c}.csv',index=False)
        A.FORM[c]='seasonal'
    pd.DataFrame(rows).to_csv(H/'scores.csv',index=False)
