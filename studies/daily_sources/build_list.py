"""Combines work/checked_*.csv, the critic's corrections and additions into daily_sources.csv and README.md."""
import pandas as pd, json, re, pathlib
H=pathlib.Path(__file__).resolve().parent; a=pd.concat([pd.read_csv(H/f'work/checked_{i}.csv',dtype=str) for i in range(1,9)],ignore_index=True).fillna(''); c=json.load(open(H/'work/critic.json',encoding='utf-8'))
cat=pd.read_csv(H/'candidates.csv',dtype=str).set_index('id').Category
for x in c['corrections']: assert (a.id==x['id']).any() and x['column'] in a, x; a.loc[a.id==x['id'],x['column']]=x['new_value']
m=pd.DataFrame(c['missing']); m.insert(0,'id',[f'N{i+1:02d}' for i in range(len(m))]); a=pd.concat([a,m],ignore_index=True).fillna(''); a['topic']=a.id.map(cat).fillna('Added by the second check')
SAME={'S297':'S044','S298':'S044','S284':'S044','S280':'S193','S294':'S225','S296':'S228','S274':'S117','S281':'S192','S257':'S003','S258':'S008','S276':'S008','S289':'S008','S292':'S008','S290':'S009','S293':'S009','S267':'S203','S299':'S040','S283':'S040','S286':'S130','S259':'S147','S295':'S226','S271':'S265','S287':'','S282':''}
SAME={k:v for k,v in SAME.items() if v and (a.id==v).any()}; a['also listed as']=a.id.map(lambda i:', '.join(k for k,v in SAME.items() if v==i)); dup=a[a.id.isin(SAME)]; a=a[~a.id.isin(SAME)].copy()
SAVED={'S044':'eurocontrol_airlines; eurocontrol_airports; eurocontrol_airport_file','S193':'norway_cars','S192':'netherlands_cars','S228':'steam_prices','S225':'steam_players','S003':'us_refinery_heat','S241':'spotify_artists','S249':'ai_data_centres','S146':'new_york_restaurants','S117':'website_ranks','S278':'france_cognac','S279':'norway_salmon','S291':'us_lng_cargoes','N01':'hong_kong_flights','N05':'taiwan_monthly_revenue','S265':'apple_app_chart','S073':'austria_power'}
assert a[a.id=='N01'].name.str.contains('Hong Kong').all() and a[a.id=='N05'].name.str.contains('Taiwan').all()
ask={'S008':'waiting for your decision'}
NAME={'save daily by script':'not saved yet','download any time, no need to save daily':'download any time (keeps its own history)','needs your free account first':'needs a free account from you','by hand only':'by hand only','not useful here':'not useful for our ideas','gone or moved':'gone or moved'}
a['status']=[('saved by our script' if i in SAVED else ask.get(i) or NAME[h]) for i,h in zip(a.id,a.how_to_collect)]; a['saver name']=a.id.map(SAVED).fillna('')
left=a[a.status=='not saved yet']; print('marked for saving but not in the saver:',left[['id','name']].values.tolist())
OVER={'N02':('not useful for our ideas','A snapshot of the moment only; a weak guide, and it would need many looks a day.'),'N03':('by hand only','Too weak a guide to earn a daily request; look by hand when needed.')}
for i,(s,r) in OVER.items(): a.loc[a.id==i,['status','reason']]=[s,r]
DATA='S040 S110 S119 S072 S073 S076 S136 S134 S130 S063 S062 S127 S124 S123 S126 S151 S153 S266 S272 S176 N04 N03 S120 S068 S242 S155 S154 S250 S244 N02 S096 S150 S163 S187 S175 S125 S194 S008 S265 S245 N08 N14 N07 N06 N10 N13 N12 N11 N15 N09 S049'.split()     # set by hand from "how it was checked"
REF='S014 S060 S300 S264 S255 S045 S115 S142 S132 S059 S128 S219 S222 S053 S048 S041 S089 S239 S140 S138 S137 S065'.split(); NOT='S092 S097 S141 S135'.split()
LAB=['data came back','only its rules, description or file details were read','asked, but it refused or gave no usable answer','not asked: described from our older source list']
assert set(DATA+REF+NOT)<=set(a.id), set(DATA+REF+NOT)-set(a.id)
a['opened during the check']=[LAB[0] if i in DATA or i in SAVED else LAB[2] if i in REF else LAB[3] if i in NOT or h.lower().startswith('from the source list') else LAB[1] for i,h in zip(a.id,a.checked_how)]
clean=lambda s: re.sub(r'\s+',' ',re.sub(r'\[Not tested\]','(not tested)',re.sub(r'\[(Caution|Failed|Too few quarters|Passed|Not testable|Failed: no lead)\]',r'(\1)',str(s)))).strip()
a['what_it_could_forecast']=a.what_it_could_forecast.map(clean)
ideas=pd.read_csv(H.parents[1]/'ideas.csv'); FIG=sorted({(f[:70].strip(),f.split(' (')[0].strip()) for f in ideas['reported figure forecast'].astype(str)},key=lambda t:-len(t[0]))     # descriptions were cut at 70 letters: use the figure's name instead
def whole(t):
    for c70,full in FIG:
        c=clean(c70)
        if len(c)>=20 and c in t: t=t.replace(c,full)
    return t
a['what_it_could_forecast']=a.what_it_could_forecast.map(whole)
V={r['company']:r['test verdict'] for r in ideas.to_dict('records')}          # current verdicts, so labels never go stale
LBL={'Not tested':'not tested'}
def relabel(t):
    for c,v in sorted(V.items(),key=lambda kv:-len(kv[0])):
        t=re.sub(re.escape(c)+r' \((?:not tested|Not tested|Caution|Failed|Too few quarters|Passed|Not testable|Failed: no lead)\)',lambda m:f'{c} ({LBL.get(v,v)})',t)
    return t
a['what_it_could_forecast']=a.what_it_could_forecast.map(relabel)
a.loc[a.id=='S044','what_it_could_forecast']='Ryanair: monthly passengers (Passed); Wizz Air: monthly seats flown (Passed) and passengers (Caution); airport passengers at Athens, Aena, Fraport and Vienna (Caution); easyJet and Lufthansa (Too few quarters)'
a.loc[a.id=='S003','what_it_could_forecast']='What we save covers US refineries only: refinery use at US refiners. Other plants (steelworks, smelters) need a list of plant positions first'
a.loc[a.id=='S044','terms']="The notice inside each workbook: may be copied in whole or in part if EUROCONTROL's copyright notice and disclaimer are included; the information may not be modified without written permission. An earlier note of ours also said 'not for commercial purposes'; that wording was not found on 17 Dec 2026 (unverified). The robots file allows the addresses."
a.loc[a.id=='N01','what_it_shows']='Every departure from Hong Kong airport, passenger and cargo, with airline, flight number, destination, and actual time or cancellation (arrivals are also offered; we save departures only).'
a.loc[a.id=='S003','data_link']='https://firms.modaps.eosdis.nasa.gov/data/active_fire/noaa-20-viirs-c2/csv/J1_VIIRS_C2_USA_contiguous_and_Hawaii_7d.csv https://firms.modaps.eosdis.nasa.gov/data/active_fire/noaa-21-viirs-c2/csv/J2_VIIRS_C2_USA_contiguous_and_Hawaii_7d.csv'
a.loc[a.id=='S265','terms']="The feed page states no terms and its robots file does not bar the address. Apple's general website terms forbid robots and copying; the owner decided on 17 Dec 2026 to save the US free chart once a day for private use."
a.loc[a.id=='S265','script_allowed']='unclear; the owner decided to use it'
d3=dup.set_index('id'); a.loc[a.id=='S044','link']=d3.link['S297'] if d3.link['S297'].startswith('http') else a.loc[a.id=='S044','link']
O=['saved by our script','waiting for your decision','download any time (keeps its own history)','needs a free account from you','by hand only','not useful for our ideas','gone or moved']
a['o']=a.status.map({s:i for i,s in enumerate(O)}); assert a.o.notna().all(),a[a.o.isna()][['id','status']]; a=a.sort_values(['o','topic','name'])
cols={'name':'source','topic':'topic','status':'how we collect it','link':'page','data_link':'direct data link (no key)','what_it_shows':'what it shows','what_it_could_forecast':'what it could forecast','updates':'updates','history':'history available','history_disappears':'is history lost if not saved?','script_allowed':'may a script read it?','terms':'terms','reason':'note','saver name':'name in our saver','opened during the check':'what we saw on 17 Dec 2026','checked_how':'how it was checked','id':'id','also listed as':'also listed as'}
a[list(cols)].rename(columns=cols).to_csv(H/'daily_sources.csv',index=False,encoding='utf-8-sig')
def cut(s,n=170):
    s=clean(s).replace('|','/'); return s if len(s)<=n else s[:n].rsplit(' ',1)[0].rstrip(',;:(')+' …'
def tab(x,extra=None):
    L=['| Source | What it shows | What it could forecast |'+(f' {extra[0]} |' if extra else ''),'|---|---|---|'+('---|' if extra else '')]
    for r in x.itertuples():
        n=f'[{cut(r.name,80)}]({r.link.split()[0]})' if r.link.startswith('http') else cut(r.name,80)
        L.append(f"| {n} | {cut(r.what_it_shows)} | {cut(r.what_it_could_forecast) or 'nothing on our list yet'} |"+(f' {extra[1](r)} |' if extra else ''))
    return '\n'.join(L)
n=a.status.value_counts(); import importlib.util,sys; sys.path.insert(0,str(H)); from sources import SOURCES; ev={1:'every day',3:'every 3 days',7:'every week'}
how=lambda r:'; '.join(('weekdays, 15th to 28th' if k=='us_lng_cargoes' else ev[SOURCES[k]['every']]) if ';' not in a.loc[a.id==r.id,'saver name'].iloc[0] else ev[SOURCES[k]['every']]+' ('+k.replace('eurocontrol_','').replace('_',' ')+')' for k in a.loc[a.id==r.id,'saver name'].iloc[0].split('; '))
use=lambda s: a[a.status==s]; linked=lambda x:x[x.what_it_could_forecast.ne('')]
K=use(O[2]); F=use(O[3]); B=use(O[4])
body=open(H/'README_template.txt',encoding='utf-8').read()
rep=dict(TOTAL=len(a),DUP=len(dup),SAVED=n[O[0]],ANY=n[O[2]],ACC=n[O[3]],HAND=n[O[4]],NOUSE=n[O[5]],GONE=n[O[6]],WAIT=n[O[1]],OPENED=int((a['opened during the check']==LAB[0]).sum()),RULES=int((a['opened during the check']==LAB[1]).sum()),REFUSED=int((a['opened during the check']==LAB[2]).sum()),NOTASKED=int((a['opened during the check']==LAB[3]).sum()),SOURCES=len(SOURCES),
 T_SAVED=tab(use(O[0]),('How often',how)),T_WAIT=tab(use(O[1]),('What is undecided',lambda r:cut(r.terms,260))),T_ANY=tab(linked(K),('History',lambda r:cut(r.history,90))),T_ACC=tab(linked(F)),T_HAND=tab(linked(B),('Why by hand',lambda r:cut(r.reason,130))),ANY2=len(K)-len(linked(K)),ACC2=len(F)-len(linked(F)),HAND2=len(B)-len(linked(B)))
for k,v in rep.items(): body=body.replace('{'+k+'}',str(v))
assert not re.search(r'\{[A-Z_0-9]+\}',body); open(H/'README.md','w',encoding='utf-8').write(body); print(n.to_string(),'\ntotal',len(a),'duplicates merged',len(dup),'opened',rep['OPENED'])
