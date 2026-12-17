"""Reads the saved releases into reported.csv: company, period, passengers (thousand), year_ago (as printed in the same release), release_date, file. First-announced values."""
import sys,re,html,glob,pathlib,csv; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'f_korea_exporters')); import pdftext, pandas as pd
H=pathlib.Path(__file__).resolve().parent; D=H/'data'; MO='january february march april may june july august september october november december'.split(); R=[]; bad=[]
def tx(p):
    h=open(p,encoding='utf-8',errors='replace').read(); t=html.unescape(re.sub(r'<[^>]+>','|',re.sub(r'(?s)<(script|style).*?</\1>','',h))); return re.sub(r'[|\s]*\|[|\s]*','|',t.replace('\xa0',' '))
num=lambda s: float(re.sub(r'[ ,]','',s))
def mon(s): return next((i+1 for i,m in enumerate(MO) if re.search(rf'\b{m}\b',s,re.I)),None)
# Finnair
for p in sorted(glob.glob(str(D/'fin/c[0-9]*.html'))):
    t=tx(p); ti=re.search(r'(?i)Finnair.{0,20}Traffic (?:Performance|Figures|Statistics)?\s*(?:in |for )?([A-Z][a-z]+) (20\d\d)',t); d=re.search(r'\b(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|December) (20\d\d)',t) ; dd=re.search(r'(Mon|Tue|Wed|Thu|Fri|Sat|Sun), (\w{3}) (\d\d), (20\d\d)',t)
    g=re.search(r'Total traffic\s*\|(?:[^|]*\|)?Passengers 1[., ]?000\s*\|([\d., ]+)\|\s*([-–+]?\s?[\d.,]+)',t)
    if not ti: ti=re.search(r'(?i)Finnair Traffic Performance ([A-Z][a-z]+) (20\d\d)',t)
    if not(ti and g and mon(ti[1])): bad.append(('fin',pathlib.Path(p).name,t[:90])); continue
    v=g[1].strip(); v=float(v.replace(' ','').replace(',','')) ; ch=float(re.sub(r'[ +]','',g[2]).replace('–','-').replace(',','.'))
    R.append(('Finnair',f'{ti[2]}-{mon(ti[1]):02d}',v,round(v/(1+ch/100),1),str(pd.Timestamp(f'{dd[3]} {dd[2]} {dd[4]}').date()),pathlib.Path(p).name,ch))
# Norwegian: traffic report pdf; glyph runs are joined before reading
for p in sorted(glob.glob(str(D/'nor/*.pdf'))):
    n=pathlib.Path(p).stem; t0=tx(D/f'nor/{n}.html'); dd=re.search(r'(\d{1,2} \w+ 20\d\d) \d\d:\d\d',t0)
    try: s=''.join(x if isinstance(x,str) else '' for x in pdftext.extract(p))
    except Exception as e: bad.append(('nor',n,repr(e)[:80])); continue
    z=re.sub(r'[\s|]+','',s); ti=re.search(r'(?i)TRAFFICFIGURES([A-Z]+)(20\d\d)',z); g=re.search(r'Passengers(\d{1,3}(?:,\d{3})+)',z)
    body=re.search(r'(?i)TRAFFICDEVELOPMENT(.*?)Traffic12',z); q=body and re.search(r'Passengers(\d{1,3},\d{3}(?:,\d{3})?)(\d{1,3},\d{3}(?:,\d{3})?)(-?\d+)%',body[1])
    if not ti and dd:                                                       # 2019 to 2021 layout: no title line, the month is in the first sentence and the year in the date
        k=re.search(r'In(January|February|March|April|May|June|July|August|September|October|November|December),?the',z); rd=pd.Timestamp(dd[1])
        if k: ti=(None,k[1],str(rd.year-(1 if k[1]=='December' else 0)))
        if not q: q=re.search(r'Loadfactor[\d.]+%[\d.]+%-?[\d.]+p\.p\.Passengers(\d{1,3}(?:,\d{3})+?)(\d{1,3}(?:,\d{3})+)(-?\d+)%Traffic12',z)
    w=re.search(r'(?i)(?:Totalnumberofpassengerswas)?(\d{1,3}(?:,\d{3})+),an?(increase|decrease|reduction)of([\d.]+)%',z)      # the sentence under the table states the exact count
    if not(ti and dd and mon(ti[1]) and (q or w)): bad.append(('nor',n,z[:110])); continue
    v1,y1,c1=(num(q[1])/1000,num(q[2])/1000,float(q[3])) if q else (None,None,None)
    if w: v2=num(w[1])/1000; c2=float(w[3])*(1 if w[2].lower()=='increase' else -1)
    if q and abs((v1/y1-1)*100-c1)<=0.6 and (not w or abs(v1/v2-1)<0.002): v,y,c=v1,y1,c1
    elif w: v,y,c=v2,round(v2/(1+c2/100),1),c2; print('  sentence used for',ti[1],ti[2],v2,'table said',v1)
    else: bad.append(('nor table only, does not agree with its own change',n,(v1,y1,c1))); continue
    R.append(('Norwegian',f'{ti[2]}-{mon(ti[1]):02d}',v,y,str(pd.Timestamp(dd[1]).date()),n+'.pdf',c))
# Norwegian months whose PDF table is only a picture: the release page's own sentence ("In August, Norwegian had 2,420,727 passengers")
got={x[1] for x in R if x[0]=='Norwegian'}
for p in sorted(glob.glob(str(D/'nor/[0-9]*.html'))):
    h=open(p,encoding='utf-8',errors='replace').read(); d=re.search(r'"datePublished":"(20\d\d-\d\d-\d\d)',h); body=re.search(r'"articleBody":"(.*?)"(?:,"provider|})',h)
    g=body and re.search(r'In ([A-Z][a-z]+),? (?:20\d\d,? )?(?:Norwegian (?:had|carried)|a total of) (\d{1,3}(?:,\d{3})+) (?:passengers|customers)',body[1]) or body and re.search(r'In ([A-Z][a-z]+),[^.]{0,60}?(\d{1,3}(?:,\d{3})+) (?:passengers|customers)',body[1])
    if not(d and g and mon(g[1])): continue
    rd=pd.Timestamp(d[1]); m=mon(g[1]); q=f'{rd.year-(m>rd.month)}-{m:02d}'
    if q not in got: R.append(('Norwegian',q,num(g[2])/1000,None,str(rd.date()),pathlib.Path(p).name,None)); got.add(q); print('  page used for',q,g[2],'|',g[0][:90])
# Icelandair: dates from the MFN list pages (file link sits inside the dated release)
DT={}
for f in glob.glob(str(D/'ice/list_*.html')):
    cur=None
    for a,b in re.findall(r'compressed-date">([^<]+)<|href="(https://storage[^"]+traffic[^"]+)"',open(f,encoding='utf-8',errors='replace').read()):
        if a: cur=a.strip()
        else: DT[b.split('/')[3][:8]]=cur
for p in sorted(glob.glob(str(D/'ice/*.pdf'))):
    try: s='\n'.join(pdftext.extract(p))
    except Exception as e: bad.append(('ice',pathlib.Path(p).name,repr(e)[:80])); continue
    z=re.sub(r'[\s|]+',' ',s); g=re.search(r'Number of Passengers\s*:?\s*([\d,]{5,})\s+([\d,]{4,})',z); ti=re.search(r'Route Network (?:1 )?([A-Z][a-z]{2})[a-z]? (\d\d)\b',z)
    if not(g and ti): bad.append(('ice',pathlib.Path(p).name,z[:110])); continue
    m=[x[:3] for x in MO].index(ti[1].lower()[:3])+1; R.append(('Icelandair',f'20{ti[2]}-{m:02d}',num(g[1])/1000,num(g[2])/1000,DT.get(pathlib.Path(p).name[:8],''),pathlib.Path(p).name,None))
d=pd.DataFrame(R,columns='company period passengers_k year_ago_k release_date file printed_change'.split()).sort_values(['company','period'])
d=d.sort_values(['company','period','release_date']).drop_duplicates(['company','period'],keep='first')
d=d[~((d.company=='Icelandair')&(d.file=='2026-11.pdf'))] if (d.file=='d7487adc_11-traffic-data.pdf').any() else d
if __name__=='__main__':
    d.to_csv(H/'reported.csv',index=False); print(d.groupby('company').agg(n=('period','size'),months=('period','nunique'),first=('period','min'),last=('period','max'))); print('unread',len(bad)); [print(' ',*b) for b in bad]
    print(d.groupby('company').tail(3).to_string())
