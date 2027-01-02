import re,glob,sys
sys.stdout.reconfigure(encoding="utf-8")
out={}
for f in glob.glob("../idea_scout/notes/round13/files/4*_work/hp_s*.xml"):
    t=open(f,encoding="utf-8").read()
    for b in re.findall(r"(?s)<url>(.*?)</url>",t):
        u=re.search(r"<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>",b); m=re.search(r"<lastmod>(.*?)</lastmod>",b)
        out[u.group(1).strip()]=m.group(1) if m else ""
k=re.compile(sys.argv[1]); 
mask="--mask" in sys.argv
for u,d in sorted(out.items(),key=lambda x:x[1]):
    s=u.rsplit("/",1)[-1]
    if "/tin-tuc/" in u and k.search(s): print(d[:10], re.sub(r"[\d-]*\d(-(trieu|nghin|ngan|ty|tan|lan|phan|tons?|mln|million|bn|usd|vnd|dong|ke-hoach|so-voi))", r"#\1", s)[:120])
print(len(out))
