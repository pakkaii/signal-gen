"""Release date printed in each release, webcast date if none, and the PDF's own stamp."""
import re,glob,os,pypdfium2 as p
from masked import text
M="janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
for f in sorted(glob.glob("data/rel/*.pdf")):
    q=os.path.basename(f)[:6]; t=re.sub(r"\s+"," ",text(f))
    y,k=int(q[:4]),int(q[5]); c=[]
    for m in re.finditer(r"(\d{1,2})[ºo°]? de ("+"|".join(M)+r")(?: de (20\d\d))?",t):
        mo=M.index(m[2])+1; yy=int(m[3]) if m[3] else (y+1 if k==4 else y)
        n=(yy-y)*12+mo-3*k
        if 1<=n<=3: c.append((yy,mo,int(m[1]),t[max(0,m.start()-45):m.start()]))
    print(q,p.PdfDocument(f).get_metadata_value("CreationDate")[2:10],"|",[(f"{a}-{b:02d}-{d:02d}",s[-38:]) for a,b,d,s in c[:3]])
