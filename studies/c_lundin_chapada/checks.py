"""After the first score. Nothing here changes the verdict."""
from score import *
import random
print('period: exported kt | copper sold t (payable) | copper sold per tonne exported % | revenue / export dollars | exports of the last month, share %')
corr=lambda a,b:(lambda ma,mb:sum((x-ma)*(y-mb) for x,y in zip(a,b))/(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))**.5)(sum(a)/len(a),sum(b)/len(b))
al=[Q('2019Q3')]+qs
for q in al: print(S(q),f"{T(q)/1e6:6.1f} {g(q,'cu_sold_t'):7.0f} {100*g(q,'cu_sold_t')/(T(q)/1e3):6.1f} {rev[q]/F(q):6.2f} {100*usd.get(q*3+2,0)/F(q):5.0f}")
print('\nyear: exported kt, copper sold t, share %, produced t, revenue m, exports m, ratio')
for y in range(2020,2027):
    k=[q for q in al if q//4==y]; a=sum(map(T,k))/1e6;b=sum(g(q,'cu_sold_t') for q in k); print(y,f"{a:.1f} {b:.0f} {b/a/10:.1f} {sum(g(q,'cu_produced_t') for q in k):.0f} {sum(rev[q] for q in k)/1e6:.0f} {sum(map(F,k))/1e6:.0f} {sum(rev[q] for q in k)/sum(map(F,k)):.2f}")
for nm,s in(('all 28',qs),('12 outside',out),('2020-23',sets['2020-2023'])):
    d=lambda f:[f(q)/f(q-1)-1 for q in s]; so=lambda q:g(q,'cu_sold_t')
    print(nm,'correlation of quarterly change: export tonnes with copper sold %.2f, export dollars with revenue %.2f, copper sold x price with revenue %.2f'%(corr(d(T),d(so)),corr(d(F),d(lambda q:rev[q])),corr(d(lambda q:so(q)*avg(q)),d(lambda q:rev[q]))))
print('\nseen after scoring (extra versions, not the verdict): export window ending one month earlier, or half of the last month carried into the next quarter')
E1=lambda q:sum(usd.get(m-1,0) for m in M(q)); E2=lambda q:F(q)-.5*usd.get(q*3+2,0)+.5*usd.get(q*3-1,0)
fc['X1']={q:tr(q,E1) for q in qs}; fc['X2']={q:tr(q,E2) for q in qs}
fc['SOLD']={q:tr(q,lambda k:g(k,'cu_sold_t')*avg(k)+g(k,'au_sold_oz')*avg(k,AU)) for q in qs}
for n in('D4','X1','X2','SOLD'):
    print(n,*[f"| {k}: miss {mean(n,s):.1f}, won against usual tonnes x price {sum(miss(n,q)<miss('A4P',q) for q in s)}/{len(s)}" for k,s in sets.items()])
print('(SOLD = what a perfect count of metal sold would give; not available before the results)')
print('\nD4 without one quarter (12 outside), miss of D4 and of usual tonnes x price, wins')
for x in out:
    s=[q for q in out if q!=x]; print(S(x),f"{mean('D4',s):.1f} {mean('A4P',s):.1f} {sum(miss('D4',q)<miss('A4P',q) for q in s)}/11")
print('without 2020Q4 to 2021Q1 (stoppage), 2020-23:',*[f"{n} {mean(n,[q for q in sets['2020-2023'] if S(q) not in('2020Q4','2021Q1')]):.1f}" for n in('D4','A4P')])
print('direction (up or down from last quarter), 12 outside: D4',sum((fc['D4'][q]>rev[q-1])==(rev[q]>rev[q-1]) for q in out),' usual tonnes x price',sum((fc['A4P'][q]>rev[q-1])==(rev[q]>rev[q-1]) for q in out))
print('average size of the quarterly move, %: outside',round(100*sum(abs(rev[q]/rev[q-1]-1) for q in out)/12,1))
import datetime
rd={Q(r['period']):datetime.date.fromisoformat(r['release_date']) for r in csv.DictReader(open('revenue.csv',encoding='utf-8'))}
end=lambda q:datetime.date(q//4+(q%4==3),(q%4+1)*3%12+1,15)
L=[(rd[q]-end(q)).days for q in qs]; print('lead in days from day 15 after quarter end:',L,'median',sorted(L)[14],'min',min(L))
q=Q('2026Q4'); print('live: Oct+Nov 2026 exports m',(usd.get(q*3,0)+usd.get(q*3+1,0))/1e6)
