"""Coverage of the town file: does every month have rows for some Brazilian town (so a missing Alto Horizonte month is a real zero)?"""
import json,glob
for y in range(2015,2027):
    d=json.load(open(f'data/2603_{y}.json',encoding='utf-8'))['data']['list']
    a={int(x['monthNumber']) for x in d}; t={int(x['monthNumber']) for x in d if x['noMunMinsgUf'].startswith('Alto Horizonte')}
    n=[sum(int(x['monthNumber'])==m for x in d) for m in range(1,13)]
    dup=len(d)-len({(x['noMunMinsgUf'],x['monthNumber']) for x in d})
    print(y,'rows per month all towns',n,'Alto Horizonte missing',sorted(set(range(1,13))-t),'duplicates',dup)
