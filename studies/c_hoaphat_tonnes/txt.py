"""Print the readable text of a saved page; digits hidden with --mask."""
import html,re,sys
sys.stdout.reconfigure(encoding="utf-8")
def text(p):
    s=open(p,encoding="utf-8",errors="replace").read()
    s=re.sub(r"(?is)<(script|style|nav|footer|header)\b.*?</\1>"," ",s)
    s=re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</li>|</h\d>|</div>","\n",s)
    s=html.unescape(re.sub(r"<[^>]+>"," ",s))
    return "\n".join(l for l in (re.sub(r"\s+"," ",x).strip() for x in s.split("\n")) if l)
if __name__=="__main__":
    for p in sys.argv[1:]:
        if p.startswith("--"): continue
        t=text(p); print("#####",p); print(re.sub(r"\d","9",t) if "--mask" in sys.argv else t)
