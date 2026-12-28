"""mr.py FILE from to: prints lines masked."""
import sys,re
from masked import mask
sys.stdout.reconfigure(encoding="utf-8")
L=open(sys.argv[1],encoding='utf8',errors='replace').read().splitlines()
for i in range(int(sys.argv[2]),int(sys.argv[3])):
    if L[i].strip(): print(i,re.sub(r"\s{3,}","   ",mask(L[i]))[:220])
