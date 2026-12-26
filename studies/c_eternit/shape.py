"""shape.py FILE START END: lines between two patterns with every digit shown as 9 only when it is behind a decimal mark, else '#'. Shows precision, not size."""
import re,sys
from masked import text
sys.stdout.reconfigure(encoding="utf-8")
def f(m):
    s=m[0]; return re.sub(r"\d+","#",re.sub(r"([.,])(\d+)",lambda k:k[1]+"9"*len(k[2]),s)) if False else ("D" if re.search(r"[.,]\d{1,2}$",s) else ("K" if re.search(r"[.,]\d{3}$",s) else "I"))
T=text(sys.argv[1]).splitlines(); on=False; n=0
for l in T:
    if re.search(sys.argv[2],l): on=True; n=0
    if on:
        q=re.sub(r"\b([1-4])([TS])(\d\d)\b",lambda m:"<"+"abcd"[int(m[1])-1]+m[2]+chr(97+int(m[3][0]))+chr(97+int(m[3][1]))+">",l)
        q=re.sub(r"\d[\d.,]*",f,q); q=re.sub(r"<([abcd])([TS])(\w)(\w)>",lambda m:str("abcd".index(m[1])+1)+m[2]+str(ord(m[3])-97)+str(ord(m[4])-97),q)
        if q.strip(): print(re.sub(r"\s{4,}","    ",q))
        n+=1
        if re.search(sys.argv[3],l) or n>40: on=False; print("-----")
