"""Dates, addresses and titles on a saved news list page (digits before units hidden)."""
import re,sys,html,glob
sys.stdout.reconfigure(encoding="utf-8")
def items(p):
    s=open(p,encoding="utf-8",errors="replace").read()
    seen=set(); out=[]
    for m in re.finditer(r'(?s)<a[^>]+href="([^"]*/tin-tuc/[^"]+\.html)"[^>]*>(.*?)</a>',s):
        t=re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",m.group(2)))).strip()
        if not t: continue
        pre=s[max(0,m.start()-600):m.start()]+s[m.end():m.end()+0]
        d=re.findall(r"\d\d/\d\d/20\d\d",pre)
        post=re.findall(r"\d\d/\d\d/20\d\d",s[m.end():m.end()+400])
        out.append((d[-1] if d else "", post[0] if post else "", m.group(1).rsplit("/",1)[-1],t))
    return out
H=lambda t: re.sub(r"\d[\d.,]*(?=\s*(tấn|triệu|nghìn|ngàn|tỷ|%|tons|phần))","#",t)
if __name__=="__main__":
    for p in sys.argv[1:]:
        print("##",p)
        for a in items(p): print(a[0],a[1],H(a[3])[:140])
