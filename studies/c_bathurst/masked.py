"""masked.py FILE PATTERN [context] [--open]: prints matching lines of a saved report (text layer, else our OCR) with every digit hidden, unless --open (used only after the rules were committed)."""
import re, subprocess, sys, glob, os
sys.stdout.reconfigure(encoding="utf-8")
def text(f):
    n=f.replace("\\","/").split("/")[-2]+"_"+os.path.basename(f)[:-4]; g=sorted(glob.glob(f"data/ocr/{n}_p*.txt"))
    if not g: return subprocess.run(["pdftotext","-layout","-enc","UTF-8",f,"-"],capture_output=True).stdout.decode("utf8","replace").replace("\r","")
    out=[]
    for p in g:
        W=[l.split("\t") for l in open(p,encoding="utf-8").read().splitlines() if l.count("\t")==4]; W=[(float(x),float(y)+float(h)/2,float(w),float(h),t) for x,y,w,h,t in W]
        W.sort(key=lambda a:a[1]); rows=[]
        for w in W:
            if rows and abs(rows[-1][0]-w[1])<max(8,.45*w[3]): rows[-1][1].append(w)
            else: rows.append([w[1],[w]])
        for _,r in rows:
            r.sort(); s=""; e=None
            for w in r: s+=("   " if e is not None and w[0]-e>40 else " ")+w[4]; e=w[0]+w[2]
            out.append(s.strip())
        out.append("\f")
    return "\n".join(out)
KEEP=re.compile(r"\b(?:FY\s?\d{2}|H[12]|Q[1-4]|20[12]\d|(?:30|31|1|01) (?:June|December|March|September|July|October|January|April))\b")
def mask(s):
    out,i="",0
    for m in KEEP.finditer(s): out+=re.sub(r"\d","#",s[i:m.start()])+m.group(); i=m.end()
    return re.sub(r"\s{3,}","  ",out+re.sub(r"\d","#",s[i:]))
if __name__=="__main__":
    op="--open" in sys.argv; a=[x for x in sys.argv[1:] if x!="--open"]
    L=text(a[0]).splitlines(); c=int(a[2]) if len(a)>2 else 0; pg=1; P=[]
    for l in L: P.append(pg+l.count("\f")); pg+=l.count("\f")
    for i in sorted({j for i,l in enumerate(L) if re.search(a[1],l) for j in range(max(0,i-c),min(len(L),i+c+1))}):
        s=L[i] if op else mask(L[i])
        if s.strip(): print(P[i],re.sub(r"\s{3,}","   ",s)[:300])
