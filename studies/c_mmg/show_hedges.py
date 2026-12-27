import re,sys,pathlib
from look_tables import text
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
D=pathlib.Path(__file__).resolve().parent/"data/docs"
for f in sorted(D.glob("p_20[12]*.pdf")):
    n=f.stem
    if n<"p_2017": continue
    L=text(n); show=set()
    for i,l in enumerate(L):
        if re.search(r"hedg|fixed price|swap hedg|collar \(|zero/low|zero.cost",l,re.I) and not re.search("drill|hole",l,re.I): show|=set(range(i,min(len(L),i+7)))
    if show: print("=====",n)
    for i in sorted(show): print("  ",re.sub(r"\s{2,}","  ",L[i])[:180])
