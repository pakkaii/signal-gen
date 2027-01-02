"""peek.py NAMEPART REGEX before after: a few lines around a match, digits hidden."""
import pathlib,re,sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
h=lambda l:"".join(x if re.fullmatch(r"(199|200|201|202)\d", x) else re.sub(r"\d", "#", x) if not re.fullmatch(r'.{0,0}',x) else x for x in re.split(r"(?<![\d.,])((?:19|20)\d\d)(?![\d.,]*\d)", l))
def hq(l): return re.sub(r'(Q#|#Q)','Q?',h(re.sub(r'\b(Q[1-4]|[1-4]Q)\b',lambda m:{'1':'Qone','2':'Qtwo','3':'Qthree','4':'Qfour'}[re.sub('Q','',m[1])],l)))
for f in sorted(pathlib.Path(__file__).resolve().parent.glob("data/texts/*.txt")):
    if re.search(sys.argv[1],f.name):
        t=[x for x in f.read_text(encoding='utf8').splitlines() if x.strip()]
        for i,l in enumerate(t):
            if re.search(sys.argv[2],l,re.I):
                print('##',f.stem[:60],i)
                for z in t[max(0,i-int(sys.argv[3])):i+int(sys.argv[4])]: print('   ',hq(z)[:200])
