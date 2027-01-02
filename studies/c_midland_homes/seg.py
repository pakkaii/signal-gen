import re,sys,pathlib
sys.stdout.reconfigure(encoding="utf-8")
H=pathlib.Path(__file__).resolve().parent
D=str.maketrans("0123456789","⓪①②③④⑤⑥⑦⑧⑨")
m=lambda s:re.sub(r"\d","#",re.sub(r"\b(20\d\d)\b",lambda k:k[0].translate(D),s))
n=int(sys.argv[2]) if len(sys.argv)>2 else 55
for f in sorted((H/"data/txt").glob(sys.argv[1])):
    t=f.read_text(encoding="utf8").splitlines()
    i=[k for k,x in enumerate(t) if re.search("segment information|^#?.{0,6}Revenues?$",x,re.I)]
    k=next((j for j in i if any(re.search("Turnover|Agency fee",y) for y in t[j:j+16])),None)
    print("=====",f.stem,k)
    if k is not None: print("\n".join(m(x) for x in t[k:k+n] if not re.fullmatch(r"[─═\s\-–#0-9]*",x)))
