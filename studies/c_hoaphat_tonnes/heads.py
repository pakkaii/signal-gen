import sys,re,glob; sys.stdout.reconfigure(encoding="utf-8")
from txt import text
H=lambda t: re.sub(r"\d[\d.,\s]*(?=\s*(tấn|triệu|nghìn|ngàn|tỷ|%|tons|phần))","#",t)
def body(p):
    L=text(p).split("\n"); i=[k for k,l in enumerate(L) if re.fullmatch(r"\d\d/\d\d/20\d\d \d\d:\d\d",l)]
    if not i: return ["?"]
    k=i[0]; e=next((j for j in range(k,len(L)) if L[j].startswith(("Bình luận","Tin liên quan"))),len(L))
    return [L[k-1],L[k]]+L[k+1:e]
if __name__=="__main__":
    n=int(sys.argv[1]); 
    for f in sys.argv[2:]:
        b=body(f); print("##",f.split("files/")[-1]); print("\n".join(H(x)[:n] for x in b))
