"""unmask.py FILE PATTERN before after: page number and plain lines (only used after the freeze)."""
import re,sys
from masked import text
sys.stdout.reconfigure(encoding="utf-8")
b,a=int(sys.argv[3]),int(sys.argv[4]); n=0
for p,t in enumerate(text(sys.argv[1]).split("\f"),1):
    L=t.splitlines()
    for i,l in enumerate(L):
        if re.search(sys.argv[2],l): print("p",p); print("\n".join(re.sub(r"\s{4,}","    ",x) for x in L[max(0,i-b):i+a] if x.strip())); break
