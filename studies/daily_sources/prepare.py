"""Every source updated daily or faster (not paid-only) from open-signal-sources.csv, plus those the studies noted, with the ideas that use them. Writes work/group_<n>.csv for checking."""
import pandas as pd, pathlib, re
H=pathlib.Path(__file__).resolve().parent; R=H.parents[1]
x=pd.read_csv(H/'candidates_raw.csv'); d=pd.read_csv(R/'ideas.csv')
def uses(n):
    q=d[d['sources used'].fillna('').str.split(';').map(lambda L:any(n.lower()==s.strip().lower() for s in L))]
    return '; '.join(f"{r.company} ({r['test verdict']})" if False else f"{r['company']} [{r['test verdict']}]: {str(r['reported figure forecast'])[:70]}" for _,r in q.iterrows()), len(q)
x['ideas_using_it'],x['n_ideas']=zip(*x.Name.map(uses)); x['origin']='open-signal-sources.csv'
c=pd.read_csv(R/'studies/collector_list.csv'); c=c[c['how often'].str.contains('dail|contin|each business|60 days|every few|7 days|weekly|every 10',case=False)]
y=pd.DataFrame({'Name':c.source,'What is there':c['what to save'],'Use it for':c.why,'Watch out for':c.blocker,'Update frequency':c['how often'],'origin':'studies/collector_list.csv'}); y['Category']='Noted by our studies'
keep=['row','Category','Name','URL','What is there','Use it for','Watch out for','Terms','Coverage','Update frequency','History','Cost','Access','Link check','ideas_using_it','n_ideas','origin']
a=pd.concat([x,y],ignore_index=True).reindex(columns=keep); a.insert(0,'id',[f'S{i+1:03d}' for i in range(len(a))]); a.to_csv(H/'candidates.csv',index=False)
G={1:['Energy & commodities','Agriculture, weather & pests','Satellite & aerial imagery'],2:['Maritime & shipping','Aviation','Land transport & footfall'],3:['Company filings & ownership','Government, legal & patents'],4:['Consumer & web data','Advertising & attention','Semiconductors & tech hardware','Trade & customs'],5:['Gaming & entertainment','AI usage & model rankings'],6:['News & social sentiment','Macro & official statistics','Maps & facility measurement','Autos & industrial output'],7:['Tools & meta-lists','Prices & e-commerce'],8:['Noted by our studies']}
(H/'work').mkdir(exist_ok=True); assert set(sum(G.values(),[]))>=set(a.Category)
for k,v in G.items(): g=a[a.Category.isin(v)]; g.to_csv(H/f'work/group_{k}.csv',index=False); print(k,len(g),(g.n_ideas>0).sum(),v)
print(len(a)); print(a.sort_values('n_ideas',ascending=False)[['Name','n_ideas']].head(40).to_string())
