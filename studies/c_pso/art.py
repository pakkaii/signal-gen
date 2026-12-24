"""Fetch one Mettis article to data/art/<slug>.html and print its text (digits masked unless --raw)."""
import re,sys,html,net
net.DEFAULT_GAP=12
def text(b):
    t=b.decode('utf8','replace')
    t=re.sub(r'<(script|style)\b.*?</\1>','',t,flags=re.S)
    t=re.sub(r'</(td|th)>',' | ',t); t=re.sub(r'</tr>',' // ',t)
    return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    raw='--raw' in sys.argv
    for u in [a for a in sys.argv[1:] if not a.startswith('--')]:
        s,h,b=net.fetch(u,net.DATA/('art/'+u.rstrip('/').split('/')[-1][:120]+'.html'))
        t=text(b); 
        i=max(0,t.find('OCAC')-900) if 'OCAC' in t else 0
        t=t[i:i+4500]; print(u,s,len(b)); print(t if raw else re.sub(r'\d','#',t)); print('-----')
