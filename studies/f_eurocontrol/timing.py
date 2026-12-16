"""How many days behind is the file? Last day held v time written, for every copy with a known write time."""
import gzip, pathlib, json, csv, pandas as pd
from email.utils import parsedate_to_datetime as P
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from source import load
lm={r[0]:r[3] for r in csv.reader(open('data/copies_log.csv')) if r[1]=='200'}
R=[]
def add(name,last,written,cap):
    w=pd.Timestamp(P(written)).tz_convert(None); c=pd.Timestamp(cap) if cap else None
    R.append(dict(copy=name,written=w,weekday=w.day_name()[:3],last_day=last.date(),days_behind_when_written=(w.normalize()-last).days,captured=c,capture_weekday=c.day_name()[:3] if c is not None else '',days_behind_when_captured=(c.normalize()-last).days if c is not None else ''))
for f in sorted(pathlib.Path('data/copies').iterdir()):
    if f.suffix=='.json':
        b=f.read_bytes(); j=json.loads((gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b).decode('utf-8')); i=j[0].index('Day'); last=pd.Timestamp(max(r[i] for r in j[2:]))
    else: last=pd.to_datetime(load(f)['Day']).max()
    add(f.name,last,lm[f.name],f.name[:14])
for n,w in {'2021-Aircraft_Operators.xlsx':'Sat, 01 Jan 2022 06:01:05 GMT','2022-Aircraft_Operators.xlsx':'Sun, 01 Jan 2023 06:32:04 GMT','live_20261216_Aircraft_Operators.xlsx':'Tue, 15 Dec 2026 07:25:13 GMT'}.items():
    add(n,pd.to_datetime(load(pathlib.Path('data/official')/n)['Day']).max(),w,None)
add('live 23 Nov 2026 (airline study)',pd.to_datetime(load(pathlib.Path('../f_airlines/data/eurocontrol/Aircraft_Operators_live.xlsx'))['Day']).max(),'Mon, 23 Nov 2026 07:25:00 GMT',None)
d=pd.DataFrame(R).sort_values('written'); d.to_csv('timing.csv',index=False); print(d.to_string())
