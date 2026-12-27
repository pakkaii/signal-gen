import sys,re; from masked import text
f,a,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); L=[l for l in text(f).splitlines() if l.strip()]
for i,l in enumerate(L):
    if re.search(a,l): print('\n'.join(re.sub(r'\s{3,}','   ',x)[:190] for x in L[i:i+n])); print('-----')
