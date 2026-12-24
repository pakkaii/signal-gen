"""Scores the frozen choices. Reads revenue.csv, sold.csv, data/2603_*.json, prices.csv. Nothing is fitted beyond trailing ratios."""
import csv,json,sys
Q=lambda s:int(s[:4])*4+int(s[5])-1; S=lambda n:f'{n//4}Q{n%4+1}'
rev={Q(r['period']):float(r['value']) for r in csv.DictReader(open('revenue.csv',encoding='utf-8'))}
sold={Q(r['period']):r for r in csv.DictReader(open('sold.csv',encoding='utf-8'))}
P={}; AU={}
for r in csv.DictReader(open('prices.csv',encoding='utf-8')): P[int(r['year'])*12+int(r['month'])-1]=float(r['copper']); AU[int(r['year'])*12+int(r['month'])-1]=float(r['gold'])
usd={};kg={}
for y in range(2015,2027):
    for x in json.load(open(f'data/2603_{y}.json',encoding='utf-8'))['data']['list']:
        if x['noMunMinsgUf']=='Alto Horizonte - GO': m=y*12+int(x['monthNumber'])-1; usd[m]=float(x['metricFOB']); kg[m]=float(x['metricKG'])
M=lambda q:[q*3,q*3+1,q*3+2]; avg=lambda q,d=P:sum(d[m] for m in M(q))/3; last=lambda q:P[q*3+2]
F=lambda q:sum(usd.get(m,0) for m in M(q)); T=lambda q:sum(kg.get(m,0) for m in M(q))
C=.75
def rep(q,v): # v(month) = value in dollars at that month's price
    now=lambda k:sum(v(m)*last(k)/P[m] for m in M(k))
    return now(q)+C*now(q-1)*(avg(q)/last(q-1)-1)
prev=lambda q:[k for k in range(q-4,q) if k in rev]
tr=lambda q,x:x(q)*sum(rev[k] for k in prev(q))/sum(x(k) for k in prev(q))
g=lambda q,k:float(sold[q][k])
def guide(q):
    if q%4==3: out=g(q,'cu_produced_t')
    else:
        s=q%4; out=((g(q,'guide_low')+g(q,'guide_high'))/2-sum(g(k,'cu_produced_t') for k in range(q-s,q)))/(4-s)
    return out*avg(q)*sum(rev[k] for k in prev(q))/sum(g(k,'cu_produced_t')*avg(k) for k in prev(q))
def pm(q): v=lambda k:g(q-1,'cu_sold_t')*avg(k)+g(q-1,'au_sold_oz')*avg(k,AU); return rev[q-1]*v(q)/v(q-1)
OURS={'D4':lambda q:tr(q,F),'T4':lambda q:tr(q,lambda k:T(k)*avg(k)),'D4R':lambda q:tr(q,lambda k:rep(k,lambda m:usd.get(m,0))),'DG':lambda q:rev[q-1]*F(q)/F(q-1)}
RIV={'L':lambda q:rev[q-1],'Y':lambda q:rev[q-4],'YG':lambda q:rev[q-4]*rev[q-1]/rev[q-5],'P':lambda q:rev[q-1]*avg(q)/avg(q-1),'PM':pm,
 'PR':lambda q:rev[q-1]*rep(q,lambda m:P[m])/rep(q-1,lambda m:P[m]),'A4P':lambda q:tr(q,avg),'G':guide}
qs=[q for q in range(Q('2019Q4'),Q('2026Q3')+1)]
fc={n:{} for n in[*OURS,*RIV]}
for q in qs:
    for n,f in{**OURS,**RIV}.items():
        try: fc[n][q]=f(q)
        except KeyError: pass
miss=lambda n,q:abs(fc[n][q]/rev[q]-1); mean=lambda n,s:100*sum(miss(n,q) for q in s)/len(s)
out=[q for q in qs if not 2020<=q//4<=2023]
sets={'outside 2020-2023':out,'2024 on':out[1:],'last 8':qs[-8:],'2020-2023':[q for q in qs if q not in out],'all':qs}
if __name__=='__main__':
    print('period reported',*fc,'(millions of dollars)')
    for q in qs: print(S(q),f'{rev[q]/1e6:7.1f}',*[f'{fc[n][q]/1e6:7.1f}' if q in fc[n] else '      -' for n in fc])
    for k,s in sets.items():
        print(f'\n{k}: {len(s)} quarters. Average miss, %'); print('  '+'  '.join(f'{n} {mean(n,[q for q in s if q in fc[n]]):.1f}'+('' if all(q in fc[n] for q in s) else f"({sum(q in fc[n] for q in s)}q)") for n in fc))
        for o in OURS: print(f'  {o:4} won against '+', '.join(f"{r} {sum(miss(o,q)<miss(r,q) for q in s if q in fc[r])}/{sum(q in fc[r] for q in s)}" for r in RIV))
    full=[r for r in RIV if all(q in fc[r] for q in out)]; h=min(full,key=lambda r:mean(r,out)); s11=out[1:]; h11=min(RIV,key=lambda r:mean(r,s11))
    print('\nhardest on all',len(out),'outside quarters:',h,'| hardest on the 11 from 2024:',h11)
    w=sum(miss('D4',q)<miss(h,q) for q in out); w8=sum(miss('D4',q)<miss(h,q) for q in qs[-8:]); a,b=mean('D4',out),mean(h,out)
    v='worth building' if len(out)>=12 and w/len(out)>=.7 and w8>=5 and a<b else 'build with caution' if a<=.9*b and w/len(out)>=.5 else 'skip'
    print(f'D4 against {h}: won {w} of {len(out)}, last 8 {w8}, miss {a:.1f} against {b:.1f}: {v}'+(' | but the rival '+h11+' is harder on 11 quarters: too few to judge against it' if h11 not in full else ''))
