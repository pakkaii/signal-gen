import json,sys,re
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open(sys.argv[1],encoding='utf8')); r=json.loads(d['result']) if isinstance(d['result'],str) else d['result']
for x in reversed(r):
    y=x['DATE_TIME'][6:10]
    if sys.argv[2]<=y<=sys.argv[3] and re.search(sys.argv[4],x['TITLE']+' '+x['LONG_TEXT'],re.I) and not (len(sys.argv)>5 and re.search(sys.argv[5],x['TITLE']+x['LONG_TEXT'],re.I)): print(x['DATE_TIME'][:10],x['FILE_INFO'],x['FILE_LINK'],'|',x['TITLE'][:110],'|',re.sub('&#x2f;','/',x['LONG_TEXT'])[-70:])
