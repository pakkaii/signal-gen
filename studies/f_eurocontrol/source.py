"""Tidy daily counts from Eurocontrol's own finished-year files and the live file. Writes operator_daily.csv, airport_daily.csv, copies.csv."""
import openpyxl, pathlib, warnings, json, csv, pandas as pd
warnings.simplefilter('ignore'); D=pathlib.Path('data')
def load(p):
    wb=openpyxl.load_workbook(p,read_only=True,data_only=True); ws=wb['Data']; ws.reset_dimensions()
    it=ws.iter_rows(values_only=True); h=list(next(it)); df=pd.DataFrame([r[:len(h)] for r in it if r and r[0]],columns=h)
    df.columns=[str(c) for c in df.columns]; return df
def tidy(df):
    c=df.columns; fl='Flights'; prev=[x for x in c if x=='Flights Previous Year' or (x.startswith('Flights 20') and '(Reference)' in x and '2019' not in x)]
    o=pd.DataFrame({'entity':df['Entity'],'day':pd.to_datetime(df['Day']),'n':pd.to_numeric(df[fl]),'d19':pd.to_datetime(df['Day 2019']),'n19':pd.to_numeric(df['Flights 2019 (Reference)'])})
    if 'Day Previous Year' in c: o['dprev']=pd.to_datetime(df['Day Previous Year']); o['nprev']=pd.to_numeric(df[prev[0]]) if prev else None
    return o
if __name__=='__main__':
    for k,out in (('Aircraft_Operators','operator_daily.csv'),('Airports','airport_daily.csv')):
        L=[]
        for y in list(range(2020,2026))+['live']:
            p=D/'official'/(f'{y}-{k}.xlsx' if y!='live' else f'live_20261216_{k}.xlsx'); t=tidy(load(p)); t['file']=str(y)
            print(p.name,len(t),t.entity.nunique(),t.day.min().date(),t.day.max().date(),'dups',t.duplicated(['entity','day']).sum()); L.append(t)
        a=pd.concat(L); a.to_csv(D/out,index=False)
        b=a.merge(a[['entity','day','n','file']],left_on=['entity','dprev'],right_on=['entity','day'],suffixes=('','_own')).dropna(subset=['nprev'])
        b['rel']=b.nprev/b.n_own-1; g=b[b.n_own>0].groupby(['file','entity']).rel.agg(['mean',lambda s:(s.abs()>0.001).mean()]); g.columns=['mean','share_diff']
        print('restated groups (prev-year column v that year own file):'); print(g[g['mean'].abs()>0.003].round(3).to_string())
